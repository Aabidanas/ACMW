from probe_sources import fetch
# Sizes verified via Hugging Face tree API before downloading: total 648,090,394 bytes.
for name,repo,path in [
 ('gba_dubai_heights.json','GBA.LoD1','LoD1/africa/e055_n30_e060_n25.json'),
 ('gba_dubai_odbl.geojson','GBA.ODbLPolygon','africa/e055_n30_e060_n25.geojson'),
 ('gba_dubai_polygon.geojson','GBA.LoD1','Polygon/africa/e055_n30_e060_n25.geojson')]:
    fetch(name,f'https://huggingface.co/datasets/zhu-xlab/{repo}/resolve/main/{path}',timeout=90)
