"""Diverse candidate generation plus time-dependent exposure and hard detour constraints."""
import datetime,json,math,time,itertools
import networkx as nx
from shapely.geometry import LineString,mapping,shape
from shapely import transform,normalize
from .routing import DistrictRouter,RoutingError
from .shadow_engine import ShadowEngine
from .solar import timestamp,SunlightError
from .exposure import evaluate_steps
from .structure_review import apply_structure_reviews

class SunlightRouter:
    def __init__(self,data_dir,mode='screening',shadow_engine=None):
        self.router=DistrictRouter(data_dir,mode);self.shadows=shadow_engine or ShadowEngine(data_dir)
        self.structure_review=apply_structure_reviews(self.router)
        self.speed=float(self.router.metadata.get('walking_speed_m_s',1.3));self.cost_cache={}

    @staticmethod
    def _flags(edge):
        value=edge.get('quality_flags',[]);return json.loads(value) if isinstance(value,str) else value

    def _candidate(self,G,path,strategy):
        edges=[];ids=[]
        for u,v in zip(path,path[1:]):
            if G.is_multigraph():k,d=min(G[u][v].items(),key=lambda kv:kv[1]['length'])
            else:d=G[u][v]['step'];k=G[u][v]['source_key']
            edges.append(d);ids.append((str(u),str(v),str(k)))
        return dict(steps=edges,edge_ids=ids,strategy=strategy,distance_m=sum(d['geometry'].length for d in edges))

    def _weighted(self,G,state,lam,scenario='central',model_supported_only=False):
        H=nx.DiGraph();H.add_nodes_from(G.nodes)
        for u,v,k,d in G.edges(keys=True,data=True):
            supported=d.get('exposure_supported') in (True,'True','true',1)
            if model_supported_only and not supported:continue
            line=d['geometry'];edge_state=state
            receiver=float(d.get('receiver_elevation_m',0))
            if supported and receiver and state['state']!='night':edge_state=self.shadows.state(state['solar']['timestamp'],scenario,receiver_elevation_m=receiver)
            key=(edge_state.get('cache_key'),normalize(line).wkb_hex,edge_state['state'],supported,receiver)
            if key not in self.cost_cache:
                proxy=0 if state['state']=='night' else (max(0,line.length-line.intersection(edge_state['shade']).length)/self.speed if supported else line.length/self.speed)
                self.cost_cache[key]=proxy
            walk=line.length/self.speed;proxy=self.cost_cache[key]
            cost=walk if lam==0 else walk+lam*proxy if lam>0 else proxy+.001*walk
            if lam==-2:cost=walk+proxy+(3*walk if 'road_centreline_sidewalk_alignment_unverified' in self._flags(d) else 0)
            if not H.has_edge(u,v) or cost<H[u][v]['cost']:H.add_edge(u,v,cost=cost,step=d,source_key=k)
        if len(self.cost_cache)>200000:self.cost_cache.clear()
        return H

    def _describe(self,candidate,departure,scenario,distance_only=False):
        if distance_only:
            walk=candidate['distance_m']/self.speed
            unsupported=sum(d['geometry'].length/self.speed for d in candidate['steps'] if d.get('exposure_supported') not in (True,'True','true',1))
            metrics=dict(walking_time_s=walk,distance_m=candidate['distance_m'],arrival=(departure+datetime.timedelta(seconds=walk)).isoformat(),modelled_sun_time_s=None,modelled_shade_time_s=None,unknown_time_s=walk,unmodelled_path_time_s=unsupported,exposure_supported=False,exposure_evaluated=False,fingerprint=[])
        else:metrics=evaluate_steps(candidate['steps'],departure,self.shadows,self.speed,30,scenario)
        coordinates=[]
        for edge in candidate['steps']:
            points=list(edge['geometry'].coords);coordinates.extend(points if not coordinates else points[1:])
        line=LineString(coordinates)
        metrics.update(strategy=candidate['strategy'],geometry=mapping(transform(line,self.router.backward,interleaved=False)),quality_flags=sorted({f for d in candidate['steps'] for f in self._flags(d)}))
        buildings=getattr(self.shadows,'buildings',None)
        if buildings is not None:
            nearby=buildings.iloc[buildings.sindex.query(line.buffer(100),predicate='intersects')]
            metrics['height_provenance_near_route']=dict(corridor_m=100,features=len(nearby),sources=nearby.height_source.value_counts().to_dict(),unmodelled_features=int((~nearby.shadow_model_supported.astype(bool)).sum()),interpretation='Proximity diagnostic, not complete shadow-influence coverage or calibrated confidence')
        return metrics

    def compare(self,origin,destination,departure,max_detour_seconds=120,arrival_deadline=None,scenario='central',paths_per_strategy=3):
        start=time.perf_counter();dt=timestamp(departure)
        if not math.isfinite(max_detour_seconds) or max_detour_seconds<0:raise SunlightError('invalid_detour','Maximum extra walking time must be finite and nonnegative')
        if not 1<=paths_per_strategy<=5:raise SunlightError('invalid_candidate_limit','paths_per_strategy must be between 1 and 5')
        deadline=timestamp(arrival_deadline) if arrival_deadline is not None else None
        if deadline is not None and deadline<dt:raise SunlightError('invalid_deadline','Arrival deadline precedes departure')
        if scenario not in ('central','lower','upper'):raise SunlightError('invalid_scenario','Height scenario must be central, lower or upper')
        if hasattr(self.shadows,'check_time'):self.shadows.check_time(dt)
        else:self.shadows.state(dt,scenario)
        G,a,z=self.router.prepare(origin,destination)
        try:path=nx.shortest_path(G,a['node'],z['node'],weight='length')
        except (nx.NetworkXNoPath,nx.NodeNotFound) as e:raise RoutingError('No connected mapped route between these access points','no_path') from e
        base=self._candidate(G,path,'shortest')
        baseline=self._describe(base,dt,scenario)
        common=dict(departure=dt.isoformat(),arrival_deadline=deadline.isoformat() if deadline else None,dataset_id=self.shadows.dataset_id,model='Ground-plane building shadows and explicitly sourced receiver planes; unmodelled structures stay unknown; <=30 s chunks and centred <=5 min buckets',comparison_metric='sun_time_bounds_s.upper',metric_definition='Conservative model-conditioned sunlight bound; known-height/route-geometry accuracy is assumed, not field verified',max_detour_seconds=max_detour_seconds,height_scenario=scenario,baseline=baseline,origin_access_point=dict(coordinate=list(self.router.backward(a['point'].x,a['point'].y)),off_network_distance_m=a['distance_m'],last_metre_connection='unverified_not_included'),destination_access_point=dict(coordinate=list(self.router.backward(z['point'].x,z['point'].y)),off_network_distance_m=z['distance_m'],last_metre_connection='unverified_not_included'),navigation_status='computational_not_field_verified')
        if deadline is not None and timestamp(baseline['arrival'])>deadline:
            return dict(**common,status='no_feasible_arrival',recommendation=None,candidates=[],runtime_s=time.perf_counter()-start)
        candidates={tuple(base['edge_ids']):base}
        snapshots=[dt,dt+datetime.timedelta(seconds=baseline['walking_time_s']/2)]
        for snapshot in snapshots:
            try:state=self.shadows.state(snapshot,scenario)
            except SunlightError:continue
            for lam,only_supported in [(0,False),(1,False),(-1,False),(1,True),(-2,False)]:
                H=self._weighted(G,state,lam,scenario,only_supported)
                try:
                    for path in itertools.islice(nx.shortest_simple_paths(H,a['node'],z['node'],weight='cost'),paths_per_strategy):
                        strategy='model-supported-only' if only_supported else 'mapped-geometry-preferred' if lam==-2 else 'length' if lam==0 else 'balanced' if lam==1 else 'sun-upper-bound'
                        candidate=self._candidate(H,path,f'{strategy}@{snapshot:%H:%M:%S}')
                        if candidate['distance_m']/self.speed<=baseline['walking_time_s']+max_detour_seconds+1e-6:candidates.setdefault(tuple(candidate['edge_ids']),candidate)
                except (nx.NetworkXNoPath,nx.NodeNotFound):continue
        evaluated=[baseline];rejected=[]
        for key,candidate in candidates.items():
            if key==tuple(base['edge_ids']):continue
            try:
                result=self._describe(candidate,dt,scenario)
                if deadline is None or timestamp(result['arrival'])<=deadline:evaluated.append(result)
            except SunlightError as e:rejected.append(dict(strategy=candidate['strategy'],code=e.code))
        robust=[x for x in evaluated if x is not baseline and baseline['sun_time_bounds_s']['lower']-x['sun_time_bounds_s']['upper']>1]
        best=min(robust or evaluated,key=lambda x:(x['sun_time_bounds_s']['upper'],x['unmodelled_path_time_s'],x['walking_time_s']))
        if not robust and baseline['sun_time_bounds_s']['upper']-best['sun_time_bounds_s']['upper']<=1:best=baseline
        balanced=min(evaluated,key=lambda x:x['walking_time_s']+x['sun_time_bounds_s']['upper'])
        same=best is baseline;partial=baseline['unmodelled_path_time_s']>1e-6 or best['unmodelled_path_time_s']>1e-6
        certainty='same_route' if same else 'conditional_interval_separation' if robust else 'overlapping_model_conditioned_bounds'
        status=('partial_exposure' if partial else 'no_improvement') if same else 'improvement_found' if robust else 'trade_off_uncertain'
        saving=(max(0,baseline['modelled_sun_time_s']-best['modelled_sun_time_s']) if baseline['modelled_sun_time_s'] is not None and best['modelled_sun_time_s'] is not None else None)
        reduction_bounds=dict(lower=0.,upper=0.) if same else dict(lower=baseline['sun_time_bounds_s']['lower']-best['sun_time_bounds_s']['upper'],upper=baseline['sun_time_bounds_s']['upper']-best['sun_time_bounds_s']['lower'])
        extra=best['walking_time_s']-baseline['walking_time_s']
        assert extra<=max_detour_seconds+1e-6
        # Physical shared-length overlap, retaining direction-independent geometry and endpoint splits.
        best_line=transform(shape(best['geometry']),self.router.forward,interleaved=False)
        base_line=transform(shape(baseline['geometry']),self.router.forward,interleaved=False)
        overlap=best_line.intersection(base_line).length/min(best_line.length,base_line.length)
        geometry_preferred=min(evaluated,key=lambda x:(x['sidewalk_alignment_unverified_time_s'],x['unmodelled_path_time_s'],x['walking_time_s']))
        return dict(**common,status=status,comparison_certainty=certainty,recommendation=None if status=='trade_off_uncertain' else best,candidate_for_review=best if status=='trade_off_uncertain' else None,best_evaluated_candidate=best,balanced=balanced,mapped_geometry_preferred_alternative=geometry_preferred,structure_review=self.structure_review,candidates=evaluated,rejected_candidates=rejected,candidate_count=len(evaluated),additional_walking_time_s=extra,modelled_sun_reduction_s=saving,modelled_sun_reduction_pct=100*saving/baseline['modelled_sun_time_s'] if saving is not None and baseline['modelled_sun_time_s']>1e-6 else None,sun_reduction_bounds_s=reduction_bounds,minimum_conditional_sun_reduction_s=max(0,reduction_bounds['lower']),route_overlap_fraction=min(1,max(0,overlap)),optimality='best evaluated under model-conditioned bounds; no global optimum or field-accuracy guarantee',runtime_s=time.perf_counter()-start)
