"""Optional source-backed review overlay; layer numbers never become metre heights."""
import json,math
import osmnx as ox
from .solar import SunlightError

def apply_structure_reviews(router):
    path=router.data_dir/'structure_review.json'
    if not path.exists():return dict(review_targets=0,verified_elevations_applied=0,blocked_edges=0)
    data=json.loads(path.read_text(encoding='utf-8'));targets={int(x['osm_way_id']):x for x in data['targets']}
    approved=data.get('verified_overrides',[]);overrides={int(x['osm_way_id']):x for x in approved}
    for value in approved:
        if value.get('verification_status')!='verified' or not value.get('source_url') or not value.get('verified_at'):
            raise SunlightError('invalid_structure_review','Overrides require verified status, dated evidence and a source URL')
        if 'deck_elevation_m' in value:
            height=value['deck_elevation_m']
            if not isinstance(height,(int,float)) or not math.isfinite(height) or not 0<=height<1000 or value.get('vertical_reference')!='local_flat_ground_plane' or value.get('shelter_status')!='verified_open':
                raise SunlightError('invalid_structure_review','Deck elevation needs metres relative to the model ground plane and verified-open shelter status; layer/clearance is insufficient')
    blocked=[];applied=set()
    for u,v,k,edge in router.graph.edges(keys=True,data=True):
        ids=edge.get('osmid',[]);ids=ids if isinstance(ids,list) else [ids]
        flags=edge.get('quality_flags',[]);flags=json.loads(flags) if isinstance(flags,str) else list(flags)
        relevant=[targets[i] for i in ids if i in targets]
        if relevant:
            flags.extend(flag for target in relevant for flag in target.get('review_flags',[]))
            edge['structure_review_way_ids']=json.dumps([t['osm_way_id'] for t in relevant])
        values=[overrides[i] for i in ids if i in overrides]
        if any(x.get('access_status')=='verified_not_public' for x in values):blocked.append((u,v,k));continue
        # All source ways of a simplified edge must have consistent evidence before the plane is adopted.
        if ids and all(i in overrides and 'deck_elevation_m' in overrides[i] for i in ids):
            elevations={overrides[i]['deck_elevation_m'] for i in ids}
            if len(elevations)!=1:raise SunlightError('inconsistent_receiver_heights','Split edges before applying different deck elevations')
            if edge.get('bridge') in ('yes',True) and not edge.get('tunnel') and not edge.get('covered') and not edge.get('indoor'):
                edge['receiver_elevation_m']=elevations.pop();edge['exposure_supported']=True
                flags=[f for f in flags if f not in ('elevation_or_indoor_exposure_unmodelled','bridge_deck_elevation_unknown')]
                flags.append('verified_receiver_plane_simplified_bridge_superstructure_omitted');applied.update(ids)
        edge['quality_flags']=json.dumps(sorted(set(flags)))
    router.graph.remove_edges_from(blocked);router.edges=ox.graph_to_gdfs(router.graph,nodes=False)
    return dict(review_targets=len(targets),verified_elevations_applied=len(applied),blocked_edges=len(blocked))
