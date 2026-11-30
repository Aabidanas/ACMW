"""Dataset-keyed local shadow cache; no requests to OSM/GBA on the serving path."""
import pathlib,json,hashlib,datetime,math,collections,time
import geopandas as gpd,pandas as pd,numpy as np
from shapely.geometry import GeometryCollection,MultiPoint,box
from shapely.ops import unary_union
from shapely.affinity import translate
from shapely import from_wkb,to_wkb,multipoints,convex_hull,intersection,union_all,is_empty,intersects
from scripts.model import shadow
from .solar import timestamp,solar_position,SunlightError

def receiver_shadow(geometry,height,min_height,elevation,azimuth,receiver_elevation=0):
    """Extruded building projected onto an explicitly sourced horizontal receiver plane."""
    top=height-receiver_elevation;bottom=max(0,min_height-receiver_elevation)
    if top<=0:return GeometryCollection()
    s=shadow(geometry,top-bottom,elevation,azimuth)
    if bottom:
        reach=bottom/math.tan(math.radians(elevation));angle=math.radians(azimuth)
        s=translate(s,-reach*math.sin(angle),-reach*math.cos(angle))
    return s

class ShadowEngine:
    def __init__(self,data_dir,bucket_seconds=300,max_memory_states=16):
        self.data_dir=pathlib.Path(data_dir);self.metadata=json.loads((self.data_dir/'dataset.json').read_text(encoding='utf-8'))
        self.crs=self.metadata['metric_crs'];self.boundary=gpd.read_file(self.data_dir/'boundary.geojson').to_crs(self.crs).geometry.iloc[0]
        self.region=self.boundary
        geo=gpd.GeoSeries([self.boundary.centroid],crs=self.crs).to_crs(4326).iloc[0];self.latitude=geo.y;self.longitude=geo.x
        self.buildings=gpd.read_file(self.data_dir/'buildings.gpkg')
        if self.buildings.crs.to_string()!=self.crs:raise SunlightError('invalid_crs','Building and metric coordinate reference systems differ')
        self.minimum=float(self.metadata['min_supported_solar_elevation_deg']);self.ceiling=float(self.metadata['height_ceiling_m'])
        self.bucket_seconds=int(bucket_seconds)
        if not 1<=self.bucket_seconds<=300:raise SunlightError('invalid_cache_interval','Shadow cache buckets must be 1–300 seconds')
        digest=hashlib.sha256(b'ShadeShift-shadow-v1-ground-parts-unknown-envelope')
        for name in ['buildings.gpkg','boundary.geojson','dataset.json']:
            with (self.data_dir/name).open('rb') as stream:
                for chunk in iter(lambda:stream.read(4*1024*1024),b''):digest.update(chunk)
        self.dataset_id=digest.hexdigest()[:24];self.cache_dir=self.data_dir/'shadow_cache'/self.dataset_id;self.cache_dir.mkdir(parents=True,exist_ok=True)
        self.memory=collections.OrderedDict();self.max_memory_states=max_memory_states;self.stats=dict(hits=0,disk_hits=0,computed=0,compute_seconds=0.)

    def check_time(self,value):
        actual=solar_position(value,self.latitude,self.longitude,self.minimum)
        if actual['state']=='unsupported_low_sun':raise SunlightError('unsupported_low_sun',f'Solar elevation {actual["elevation_deg"]:.2f}° is below the {self.minimum:g}° data-buffer limit')
        return actual

    def state(self,value,scenario='central',receiver_elevation_m=0):
        if not math.isfinite(receiver_elevation_m) or not 0<=receiver_elevation_m<self.ceiling:raise SunlightError('invalid_receiver_height','Receiver elevation must be a finite, nonnegative height below the data ceiling')
        if scenario not in ('central','lower','upper'):raise SunlightError('invalid_scenario','Height scenario must be central, lower or upper')
        dt=timestamp(value);actual=self.check_time(dt)
        if actual['state']=='night':return dict(shade=GeometryCollection(),unknown=GeometryCollection(),state='night',solar=actual,cache_key=None)
        seconds=int(dt.timestamp());bucket=seconds//self.bucket_seconds*self.bucket_seconds+self.bucket_seconds/2
        representative=datetime.datetime.fromtimestamp(bucket,dt.tzinfo)
        solar=solar_position(representative,self.latitude,self.longitude,self.minimum)
        if solar['state']!='supported_daylight':raise SunlightError('unsupported_cache_boundary','The time bucket crosses the supported daylight boundary; choose a time farther from low sun')
        key=f'{representative:%Y%m%dT%H%M%S}_{scenario}_{self.bucket_seconds}'+(f'_receiver_{receiver_elevation_m:.6f}' if receiver_elevation_m else '')
        if key in self.memory:
            self.stats['hits']+=1;result=self.memory.pop(key);self.memory[key]=result;return result
        shade_file=self.cache_dir/(key+'_shade.wkb');unknown_file=self.cache_dir/(key+'_unknown.wkb')
        if shade_file.exists() and unknown_file.exists():
            shade=from_wkb(shade_file.read_bytes());unknown=from_wkb(unknown_file.read_bytes());self.stats['disk_hits']+=1
        else:
            start=time.perf_counter();az=math.radians(solar['azimuth_deg']);tan=math.tan(math.radians(solar['elevation_deg']));parts=[];envelopes=[]
            heights=self.buildings.height_m.copy()
            floors=self.buildings.height_source.eq('osm_floor_estimate');predicted=self.buildings.height_source.eq('global_building_atlas')
            if scenario!='central':
                heights.loc[floors]=self.buildings.loc[floors,'floor_count']*({'lower':2.8,'upper':4.0}[scenario])
                heights.loc[predicted]*={'lower':.8,'upper':1.2}[scenario]
            if heights.dropna().max()>self.ceiling:raise SunlightError('height_exceeds_buffer_ceiling','Height scenario exceeds the declared acquisition ceiling')
            support=self.buildings.shadow_model_supported.astype(bool)
            distance=self.buildings.distance(self.region)
            eligible=self.buildings[support&(heights>receiver_elevation_m)&(distance<=(heights-receiver_elevation_m)/tan)]
            for i,row in eligible.iterrows():
                h=float(heights.loc[i]);mh=min(float(row.min_height_m),h)
                s=receiver_shadow(row.geometry,h,mh,solar['elevation_deg'],solar['azimuth_deg'],receiver_elevation_m)
                clipped=s.intersection(self.region)
                if not clipped.is_empty:parts.append(clipped)
            # Unresolved heights/parent remainders get only a conservative POTENTIAL-INFLUENCE envelope.
            # The ceiling is not assigned to their height_m or presented as a predicted building shadow.
            uncertain=self.buildings[~support&(distance<=(self.ceiling-receiver_elevation_m)/tan)]
            dx=-(self.ceiling-receiver_elevation_m)/tan*math.sin(az);dy=-(self.ceiling-receiver_elevation_m)/tan*math.cos(az)
            if len(uncertain):
                bounds=uncertain.bounds.to_numpy();w,s,e,n=bounds.T
                corners=np.stack([np.column_stack([w,s]),np.column_stack([w,n]),np.column_stack([e,n]),np.column_stack([e,s])],axis=1)
                hulls=convex_hull(multipoints(np.concatenate([corners,corners+np.array([dx,dy])],axis=1)))
                clipped=intersection(hulls[intersects(hulls,self.region)],self.region)
                envelopes=list(clipped[~is_empty(clipped)])
            shade=unary_union(parts);unknown=unary_union(envelopes)
            shade_file.write_bytes(to_wkb(shade));unknown_file.write_bytes(to_wkb(unknown))
            self.stats['computed']+=1;self.stats['compute_seconds']+=time.perf_counter()-start
        result=dict(shade=shade,unknown=unknown,state='supported_daylight',solar=solar,cache_key=key)
        self.memory[key]=result
        while len(self.memory)>self.max_memory_states:self.memory.popitem(last=False)
        return result
