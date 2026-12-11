# Data dictionary in easy language

Each CSV is one table; its first line names the columns. Canonical JSON contains the same tables as lists. Empty CSV cells become SQL NULL where the model permits missing information. Original values stay in provenance and raw evidence.

## sources

| Field | Easy meaning |
| --- | --- |
| `source_id` | Unique internal label for this evidence receipt. Other tables link to it. |
| `source_name` | Name of the data provider or disclosed transcription. |
| `source_url` | Original request address, if available. |
| `accessed_at` | Recorded retrieval time; null if the supplied/manual source has no separate retrieval timestamp. |
| `raw_path` | Original evidence file inside the project. |
| `sha256` | Fingerprint of that evidence file. |
| `status` | Whether this is usable, rejected, provided, or manually transcribed evidence. |
| `method` | How it was collected. |
| `parent_source_id` | Earlier evidence from which this source was transcribed. |

## states

| Field | Easy meaning |
| --- | --- |
| `state_id` | This table's internal record identifier; not necessarily an official code. |
| `name` | Canonical display name. |
| `official_code` | Official identifier preserved as text, including leading zeros. |
| `source_id` | Link to the evidence receipt in sources. |

## districts

| Field | Easy meaning |
| --- | --- |
| `district_id` | This table's internal record identifier; not necessarily an official code. |
| `name` | Canonical display name. |
| `official_code` | Official identifier preserved as text, including leading zeros. |
| `state_id` | Link to the related state record. |
| `source_id` | Link to the evidence receipt in sources. |

## tehsils

| Field | Easy meaning |
| --- | --- |
| `tehsil_id` | This table's internal record identifier; not necessarily an official code. |
| `name` | Canonical display name. |
| `official_code` | Official identifier preserved as text, including leading zeros. |
| `district_id` | Link to the related district record. |
| `source_id` | Link to the evidence receipt in sources. |

## villages

| Field | Easy meaning |
| --- | --- |
| `village_id` | This table's internal record identifier; not necessarily an official code. |
| `name` | Canonical display name. |
| `name_original` | Original source name, if present. |
| `official_code` | Official identifier preserved as text, including leading zeros. |
| `tehsil_id` | Link to the related tehsil record. |
| `source_id` | Link to the evidence receipt in sources. |

## locations

| Field | Easy meaning |
| --- | --- |
| `location_id` | This table's internal record identifier; not necessarily an official code. |
| `latitude` | North/south coordinate in WGS84 degrees. |
| `longitude` | East/west coordinate in WGS84 degrees. |
| `basis` | How the coordinate was obtained. |
| `quality` | Recorded quality or approximation label. |
| `source_crs` | Rule used to interpret the original map numbers. |
| `source_id` | Link to the evidence receipt in sources. |

## parcels

| Field | Easy meaning |
| --- | --- |
| `parcel_id` | This table's internal record identifier; not necessarily an official code. |
| `khasra_no` | Plot label scoped by village. |
| `khata_no` | Land-record account identifier; preserve zeros. |
| `gata_unique_code` | Longer official plot identifier from the record. |
| `village_id` | Link to the related village record. |
| `area_recorded` | Numeric area stated by the source. |
| `area_unit` | Standard name for the recorded unit. |
| `area_ha` | Recorded area expressed in hectares. |
| `area_m2` | Recorded area expressed in square metres. |
| `geometry_json` | Exact polygon GeoJSON when available; currently null. |
| `geometry_status` | Why the exact parcel polygon is unavailable. |
| `reference_location_id` | Link to the labelled estimated reference point. |
| `source_envelope_json` | The source's enclosing rectangle, not the exact parcel polygon. |
| `source_crs` | Rule used to interpret the original map numbers. |
| `source_id` | Link to the evidence receipt in sources. |

## owners

| Field | Easy meaning |
| --- | --- |
| `owner_id` | This table's internal record identifier; not necessarily an official code. |
| `owner_name` | Cleaned recorded holder label; source annotations remain visible. |
| `owner_name_original` | The source name before normalization. |
| `owner_name_latin` | Latin spelling if verified; currently unknown rather than guessed. |
| `owner_name_script` | Writing system, here Devanagari. |
| `owner_type` | Source record entry category, not an adjudication of legal title. |
| `guardian_text` | Related guardian/parent/spouse wording as recorded. |
| `residence_text` | Recorded residence wording. |
| `source_id` | Link to the evidence receipt in sources. |

## ownership

| Field | Easy meaning |
| --- | --- |
| `ownership_id` | This table's internal record identifier; not necessarily an official code. |
| `parcel_id` | Link to the related parcel record. |
| `owner_id` | Link to the related owner record. |
| `source_order` | Holder's numbered source position. |
| `share_numerator` | Top number of the ownership fraction. |
| `share_denominator` | Bottom number of the ownership fraction. |
| `share_area_ha` | Recorded holder area share in hectares. |
| `source_id` | Link to the evidence receipt in sources. |

## infrastructure

| Field | Easy meaning |
| --- | --- |
| `asset_id` | This table's internal record identifier; not necessarily an official code. |
| `osm_type` | OpenStreetMap node or way. |
| `osm_id` | Original OSM object identifier. |
| `asset_type` | Road, railway line/station, canal, or other waterway. |
| `name` | Canonical display name. |
| `name_original` | Original source name, if present. |
| `canonical_ref` | Formatted route/reference such as NH-334. |
| `aliases_json` | Alternative source names and old references, stored as a JSON list. |
| `geometry_json` | Exact polygon GeoJSON when available; currently null. |
| `distance_m` | Straight-line metres from an estimated official-envelope midpoint to mapped geometry. |
| `distance_basis` | The explicit approximation and method for that distance. |
| `reference_location_id` | Link to the labelled estimated reference point. |
| `tags_json` | Original OSM labels preserved as JSON. |
| `source_id` | Link to the evidence receipt in sources. |

## climate_observations

| Field | Easy meaning |
| --- | --- |
| `observation_id` | This table's internal record identifier; not necessarily an official code. |
| `parcel_id` | Link to the related parcel record. |
| `location_id` | Link to the related location record. |
| `observation_date` | Source daily/product date in ISO year-month-day format. |
| `temp_c` | Temperature in Celsius; null is missing. |
| `precip_mm` | Rainfall amount for the daily interval in millimetres; zero is valid. |
| `solar_kwh_m2` | Solar energy in kWh per square metre for the daily interval. |
| `time_standard` | NASA's reported time convention, LST. |
| `scope` | What the observation/reference does and does not represent. |
| `source_id` | Link to the evidence receipt in sources. |

## satellite_images

| Field | Easy meaning |
| --- | --- |
| `image_id` | This table's internal record identifier; not necessarily an official code. |
| `parcel_id` | Link to the related parcel record. |
| `observation_date` | Source daily/product date in ISO year-month-day format. |
| `layer` | NASA's advertised image product identifier. |
| `image_path` | Saved browse picture. |
| `coverage_json` | Geographic window requested for the browse picture. |
| `ndvi` | Exact scalar parcel NDVI if acquired; currently null. |
| `land_cover` | Verified land-cover class if acquired; currently null. |
| `scope` | What the observation/reference does and does not represent. |
| `source_id` | Link to the evidence receipt in sources. |

## provenance

| Field | Easy meaning |
| --- | --- |
| `provenance_id` | This table's internal record identifier; not necessarily an official code. |
| `entity_type` | Which canonical table the field belongs to. |
| `entity_id` | Which record the field belongs to. |
| `field_name` | Which fact was normalized. |
| `original_value` | Value read from the source, encoded as JSON text. |
| `normalized_value` | Value stored after the stated rule, encoded as JSON text. |
| `rule` | Explanation of the transformation or retained unknown. |
| `source_id` | Link to the evidence receipt in sources. |
| `locator` | Where to check the source, such as a holder row or JSON date key. |
| `quality` | Recorded quality or approximation label. |

## graph_nodes

| Field | Easy meaning |
| --- | --- |
| `node_id` | Link to the related node record. |
| `node_type` | Ontology class of the graph node. |
| `label` | Human-readable graph node name. |
| `properties_json` | The node/edge's properties stored as labelled JSON. |
| `source_id` | Link to the evidence receipt in sources. |

## graph_edges

| Field | Easy meaning |
| --- | --- |
| `edge_id` | Link to the related edge record. |
| `source_node` | Starting graph node. |
| `relation` | Meaning of the connection, such as owned_by. |
| `target_node` | Ending graph node. |
| `properties_json` | The node/edge's properties stored as labelled JSON. |
| `source_id` | Link to the evidence receipt in sources. |
