"""Conservative graph access-point routing; never invent last-metre connectors."""
import pathlib,json,math
import geopandas as gpd,networkx as nx,osmnx as ox
from shapely.geometry import Point,LineString,mapping
from shapely.ops import substring,unary_union
from shapely import transform
from pyproj import Transformer

class RoutingError(ValueError):
    def __init__(self,message,code='unsupported_route'):
        super().__init__(message);self.code=code

class DistrictRouter:
    def __init__(self,data_dir,mode='screening',allow_boundary_halo=False):
        self.data_dir=pathlib.Path(data_dir)
        if mode not in ('screening','mapped_paths'):raise RoutingError('Unknown routing mode')
        filename='walking_mapped_paths.graphml' if mode=='mapped_paths' else ('walking_halo.graphml' if allow_boundary_halo else 'walking_inside.graphml')
        self.graph=ox.load_graphml(self.data_dir/filename)
        self.boundary=gpd.read_file(self.data_dir/'boundary.geojson').to_crs(32640).geometry.iloc[0]
        water_path=self.data_dir/'water.geojson'
        self.water=unary_union(list(gpd.read_file(water_path).to_crs(32640).geometry)) if water_path.exists() else None
        self.forward=Transformer.from_crs(4326,32640,always_xy=True).transform
        self.backward=Transformer.from_crs(32640,4326,always_xy=True).transform
        self.mode=mode;self.allow_boundary_halo=allow_boundary_halo
        self.edges=ox.graph_to_gdfs(self.graph,nodes=False)
        self.metadata=json.loads((self.data_dir/'dataset.json').read_text(encoding='utf-8'))

    def _snap(self,coordinate,max_snap_m):
        lon,lat=coordinate
        if not (math.isfinite(lon) and math.isfinite(lat)):raise RoutingError('Coordinates must be finite lon/lat')
        point=Point(*self.forward(lon,lat))
        if not self.boundary.covers(point):raise RoutingError('Endpoint outside Business Bay district boundary','out_of_coverage')
        if self.water is not None and self.water.covers(point):raise RoutingError('Endpoint on mapped water; choose a verified land access point','endpoint_on_water')
        if self.edges.empty:raise RoutingError('No mapped network available')
        index=int(self.edges.sindex.nearest(point,return_all=False)[1][0]);edge=self.edges.iloc[index]
        snapped=edge.geometry.interpolate(edge.geometry.project(point));distance=point.distance(snapped)
        if distance>max_snap_m:raise RoutingError(f'No eligible mapped path within {max_snap_m:g} m; nearest is {distance:.1f} m away','no_nearby_path')
        u,v,k=self.edges.index[index]
        return dict(edge=(u,v,k),point=snapped,requested=point,distance_m=distance)

    def prepare(self,origin,destination,max_snap_m=35):
        """Return a request-local directed graph with both access points inserted."""
        a=self._snap(origin,max_snap_m);z=self._snap(destination,max_snap_m)
        if a['point'].distance(z['point'])<.01:raise RoutingError('Endpoints resolve to the same mapped access point','same_access_point')
        G=self.graph.copy();snaps=[a,z]
        for i,s in enumerate(snaps):
            u,v,k=s['edge'];s['node']=f'__endpoint_{i}'
            for endpoint in (u,v):
                if s['point'].distance(Point(G.nodes[endpoint]['x'],G.nodes[endpoint]['y']))<.01:s['node']=endpoint;break
            if isinstance(s['node'],str):G.add_node(s['node'],x=s['point'].x,y=s['point'].y)
        # Split selected physical edges in both mapped directions, including two points on one edge.
        selected=[self.graph.edges[s['edge']]['geometry'] for s in snaps]
        physical_endpoints={frozenset(s['edge'][:2]) for s in snaps}
        for u,v,k,d in list(self.graph.edges(keys=True,data=True)):
            if frozenset((u,v)) not in physical_endpoints:continue
            line=d['geometry']
            if not any(line.hausdorff_distance(g)<.05 for g in selected):continue
            cuts=[(0,u),(line.length,v)]
            for s in snaps:
                if isinstance(s['node'],str) and line.distance(s['point'])<.05:
                    cuts.append((line.project(s['point']),s['node']))
            cuts.sort(key=lambda x:x[0])
            if len(cuts)==2:continue
            G.remove_edge(u,v,k)
            for (p,n),(q,m) in zip(cuts,cuts[1:]):
                if q-p<=.001:continue
                geom=substring(line,p,q);data=dict(d,geometry=geom,length=geom.length)
                G.add_edge(n,m,**data)
        return G,a,z

    def route(self,origin,destination,max_snap_m=35,weight='length'):
        """Return shortest graph path between nearby mapped access points, not verified navigation."""
        G,a,z=self.prepare(origin,destination,max_snap_m)
        try:path=nx.shortest_path(G,a['node'],z['node'],weight=weight)
        except (nx.NetworkXNoPath,nx.NodeNotFound) as e:raise RoutingError('No connected mapped route between these access points','no_path') from e
        selected_edges=[]
        for u,v in zip(path,path[1:]):selected_edges.append(min(G[u][v].values(),key=lambda d:float(d.get(weight,d['length']))))
        coordinates=[]
        for d in selected_edges:
            points=list(d['geometry'].coords)
            if coordinates and Point(coordinates[-1]).distance(Point(points[0]))>.1:raise RoutingError('Discontinuous mapped edge geometry')
            coordinates.extend(points if not coordinates else points[1:])
        line=LineString(coordinates);length=sum(d['geometry'].length for d in selected_edges)
        def read_flags(value):return json.loads(value) if isinstance(value,str) else value
        flags=sorted({flag for d in selected_edges for flag in read_flags(d.get('quality_flags',[]))})
        outside=line.difference(self.boundary).length
        if outside>.5 and not self.allow_boundary_halo:raise RoutingError('Route leaves the supported district domain')
        return dict(status='computational_route_not_field_verified',mode=self.mode,distance_m=length,walking_time_s=length/1.3,walking_speed_m_s=1.3,origin_access_point=dict(coordinate=list(self.backward(a['point'].x,a['point'].y)),off_network_distance_m=a['distance_m'],last_metre_connection='unverified_not_included'),destination_access_point=dict(coordinate=list(self.backward(z['point'].x,z['point'].y)),off_network_distance_m=z['distance_m'],last_metre_connection='unverified_not_included'),quality_flags=flags,exposure_supported=all(d.get('exposure_supported') in (True,'True','true',1) for d in selected_edges),outside_district_m=outside,geometry=mapping(transform(line,self.backward,interleaved=False)),node_path=path)
