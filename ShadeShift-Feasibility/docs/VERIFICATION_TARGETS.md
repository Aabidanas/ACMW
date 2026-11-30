# Business Bay — exact verification targets

For the November 30, 2026 noon bus-stop-access-point → Choithrams-access-point comparison. This is a model audit, not walking directions.

## Start with these six buildings

| Label | OSM name | Model height | Floors tagged | Coordinate (lat, lon) | Fixed-route saving lost if this building alone is omitted |
| --- | --- | --- | --- | --- | --- |
| B1 | [Falcon Tower](https://www.openstreetmap.org/way/532853132) | 163 m, explicit OSM | 42 | 25.193510, 55.263244 | 51.0 s |
| B2 | [Unnamed mapped building](https://www.openstreetmap.org/way/685000020) | 210 m, explicit OSM | 49 | 25.191425, 55.261797 | 37.8 s |
| B3 | [City Premiere Hotel Apartment](https://www.openstreetmap.org/way/532853128) | 140 m, explicit OSM | 43 | 25.193037, 55.262907 | 36.1 s |
| B4 | [Manazel Al Safa Tower](https://www.openstreetmap.org/way/532853133) | 248 m, explicit OSM | 59 | 25.193834, 55.263727 | 34.5 s |
| B5 | [MBK Tower](https://www.openstreetmap.org/way/532853124) | 200 m, explicit OSM | 59 | 25.192364, 55.262248 | 33.7 s |
| B6 | [Escape Tower](https://www.openstreetmap.org/way/532853125) | 172 m, explicit OSM | 40 | 25.191896, 55.261967 | 12.9 s |

Names, heights and floor counts above are mapped attributes. They have not been independently verified. Do not guess the unnamed tower’s name. Check that the footprint outlines the tower rather than its podium, that the height covers the relevant roof/walls, and whether other structures or canopies affect the walking side. Use a building owner/developer source or identifiable public record and record its URL/date. Floor count alone does not verify metre height.

The last column removes one building while keeping all other shadows and both routes fixed. Overlaps mean these values must not be added as a partition of the total saving. All six have explicit OSM heights; none is a GBA prediction. The modelled noon saving for these two fixed paths is unchanged by omitting GBA fills, but that does not verify OSM heights.

## Walking checks

### P1 — 25.191092, 55.261437

Check the actual bus stop connection: POI is 23.9 m from the graph node; no connector was invented.

### P2 — 25.192750, 55.266818

Check the actual shop entrance connection: POI is 14.4 m from the graph node; no connector was invented.

### P3 — 25.191983, 55.261677

27 m mapped tertiary section. Sidewalk tags: ['right']. Verify which side is walkable, crossings, public access and the real sidewalk position. [OSM way 254244750](https://www.openstreetmap.org/way/254244750)

### P4 — 25.193452, 55.262959

125 m mapped service section. Sidewalk tags: absent. Verify which side is walkable, crossings, public access and the real sidewalk position. [OSM way 1095923678](https://www.openstreetmap.org/way/1095923678)

### P5 — 25.193968, 55.266279

84 m mapped tertiary section. Sidewalk tags: ['right']. Verify which side is walkable, crossings, public access and the real sidewalk position. [OSM way 484101121](https://www.openstreetmap.org/way/484101121)

## Most important limitation

P3–P5 are modelled along road geometry, with sparse sidewalk detail. A sidewalk on the other side of the street can receive different shade. The 3.69-minute saving must be re-evaluated on the actual walkable polylines before being advertised as verified. Checking that a road exists is not sufficient. Use existing imagery or local knowledge first; there is no need to travel to verify this during the hackathon. Do not enter private areas or cross a road solely to match the plotted line.

## Visuals

![Verification map](../outputs/maps/business_bay_verification_map.png)

![Six building extrusions](../outputs/maps/business_bay_buildings_3d.png)

## Reproduction check

The initial combined building crop, with the same parent exclusions/minimum heights as the focused proof, exactly reproduces the cached comparison: baseline and alternative sunlight differences are below 0.01 seconds. See `outputs/reports/verification_targets.json` for all 11 contributing buildings, source IDs and all route sections.