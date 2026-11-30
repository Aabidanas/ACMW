"""Metadata acquisition only; never stream the GBA viewer WFS."""
from probe_sources import fetch,ROOT
fetch('gba_lod1_index.geojson','https://huggingface.co/datasets/zhu-xlab/GBA.LoD1/resolve/main/representative/lod1.geojson')
fetch('gba_produce.py','https://huggingface.co/datasets/zhu-xlab/GBA.LoD1/resolve/main/produce_lod1.py')
fetch('gba_hf_readme.md','https://huggingface.co/datasets/zhu-xlab/GBA.LoD1/resolve/main/README.md')
fetch('pulse_floor.html','https://www.dubaipulse.gov.ae/data/dm-registration/dm_building_floor_level_information-open')
fetch('pulse_building.html','https://www.dubaipulse.gov.ae/data/dm-registration/dm_building_information-open')
fetch('overture_catalog.json','https://stac.overturemaps.org/catalog.json')
