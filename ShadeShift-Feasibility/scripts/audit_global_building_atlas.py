import json
from probe_sources import fetch,ROOT
# Official tile index names the Dubai tile under africa, despite its geography.
for repo,folder in [('GBA.LoD1','LoD1'),('GBA.LoD1','Polygon'),('GBA.ODbLPolygon','')]:
    name=repo.replace('.','_')+'_'+(folder or 'root')+'_tree.json'
    url=f'https://huggingface.co/api/datasets/zhu-xlab/{repo}/tree/main/'+(folder+'/' if folder else '')+'africa'
    fetch(name,url)
fetch('gba_height_index.geojson','https://huggingface.co/datasets/zhu-xlab/GBA.LoD1/resolve/main/representative/height_zip.geojson')
fetch('pulse_ckan_search.json','https://www.dubaipulse.gov.ae/api/3/action/package_search?q=building&rows=10')
fetch('pulse_floor_ckan.json','https://www.dubaipulse.gov.ae/api/3/action/package_show?id=dm_building_floor_level_information-open')
