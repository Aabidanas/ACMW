"""Acquire a documented OSM community boundary using the established public API."""
from probe_sources import fetch
fetch('business_bay_boundary_full.osm','https://api.openstreetmap.org/api/0.6/relation/18471755/full',timeout=45)
