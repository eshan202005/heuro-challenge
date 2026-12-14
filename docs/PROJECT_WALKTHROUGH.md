# Beginner explanation of the whole project

This is a study guide for the actual files, not a claim that you independently wrote every line. AI assistance is disclosed in the repository. If you cannot explain a particular function, inspect it and say so rather than guessing.

## The story to explain first

We combined public information for Khasra 798, Mataur village 118661, Sardhana, Meerut, Uttar Pradesh. Original evidence stays unchanged. Python extracts and standardizes facts into separate tables with provenance. PostgreSQL/PostGIS stores ordinary and geographic data. Explicit ontology definitions describe types/relationship meanings; a script maps database records into a populated graph. SQL generates six answer groups. Tests check important rules and consistency.

Main flow: collect original evidence -> verify -> normalize -> load database -> build graph -> query answers -> check -> render demonstration/package.

## Follow one value from beginning to end

BhuNaksha readable text says area 0.025000 Hectare. normalize.py parses it and calculates 0.025 x 10000 = 250 square metres. A parcel record is written to parcels.csv and canonical_data.json. database.py inserts it into the parcels table. build_graph.py puts its properties on the Parcel node. answer_questions.py retrieves area through SQL and writes answers.md/answers.json. A provenance record preserves original value, conversion rule, source and locator. A unit test checks the conversion.

## Follow one relationship

owners.csv identifies a holder. ownership.csv links the holder ID to P_118661_798 with a fraction. build_graph.py turns the holder into an Owner node and the ownership row into an owned_by edge. The edge carries fraction/area/source information. owned_by means a current recorded holder in the source, not a legal judgment. Each row is a source entry; equal person names are not automatically merged.

## What extraction actually did

- Bhulekh image PDF: preserved. Share fractions were transcribed into data/manual/ownership_shares.csv and checked by source order, fraction totals and area totals. No automated OCR stage is implemented.
- BhuNaksha plot-info text: regex parses identifiers/area and current-holder entries. Historical orders are excluded from the current-holder section.
- BhuNaksha map JSON: Base64 decoded to PNG for viewing. Separate structured bounds and CRS produce a labelled estimated reference point. Decoding does not extract an exact polygon.
- GeoDashboard HTML: HTMLParser reads table cells and selects the village-code row.
- NASA POWER JSON: date-keyed parameters become 31 daily records; solar MJ/m2 is divided by 3.6; missing -999 becomes null; actual zero rain remains zero.
- OSM XML: nodes supply coordinates, ways connect them, tags identify roads/rail/stations/waterways. Shapes are built directly from coordinates.
- GIBS PNG/receipts: images remain files. Rows store path/date/layer/coverage/source, not image bytes. Coverage comes from the request rectangle. Exact numeric parcel NDVI and land cover remain null.

## Essential terms

- Table: a register with rows (records) and columns (properties).
- Primary key: unique row identifier. Foreign key: link to an existing row in another table.
- Normalization: consistent names/units/IDs and separate related entity tables.
- Canonical: our selected standard representation.
- Provenance: where a field came from and how it changed.
- Ontology: definitions of types and relationship meanings. Explicitly designed, not automatically inferred from CSV.
- Knowledge graph: actual entities (nodes) and relationships (edges) built from database records.
- RDF triple: subject, relationship, object. Turtle is a readable RDF format; RDFLib writes/reads it.
- PostgreSQL: database. PostGIS: geographic extension with point/line/polygon types and spatial functions/indexes.
- CRS: coordinate reference system. EPSG:4326 uses longitude/latitude; EPSG:32644 is the local projected metre system used for distances.
- Docker: runs the prepared database container. Python scripts run on the host. Volume: persistent database storage.
- API: program-to-service request interface. JSON/XML/HTML: different structured text formats that require different parsers.
- SHA-256: file fingerprint checking byte consistency, not factual truth.
- Transaction: commit the successful database operation or roll it back on error.
- Reproducible: rerun documented processing from saved evidence and obtain consistent substantive results.
- Idempotent reload: repeated runs replace the generated snapshot without appending duplicates.
- AI agent: software choosing actions/tools. This submission is a deterministic data pipeline, not an agent application; an agent could query it later.

## Facts and limitations to remember

One parcel; 16 recorded holders; area 0.025 ha = 250 m2; 31 climate days; 340 cleaned infrastructure features, 333 within the defined 5 km; three reference images; 412 graph nodes and 810 edges; 5008 field-provenance rows; saved primary results show 14 checks passed.

Exact vector polygon returned 401 authorization required. The reference point is an official-bounds midpoint, not a surveyed centroid. Distances are straight-line estimates to mapped shapes, not travel or exact boundary distances. NASA data uses the supplied village coordinate. NDVI browse imagery does not justify exact parcel NDVI. Informational land records are not legal adjudication. OSM coverage is incomplete and feature counts include segments.

## Demonstration order

1. README: goal, setup, source choices, limits.
2. One raw source + receipt: immutable evidence and fingerprint.
3. parcels.csv, owners.csv, ownership.csv: organized linked tables.
4. provenance.csv: how to trace area back to source.
5. sql/schema.sql: table keys/checks and PostGIS geometry columns.
6. ontology/ontology.ttl versus knowledge_graph.json: definitions versus actual facts.
7. outputs/answers.md: query-generated answers with limits.
8. outputs/validation.log: what tests checked.

Run from the actual project folder, with Docker database running:

```powershell
.\.venv\Scripts\python.exe scripts/run_pipeline.py --backend postgres
.\.venv\Scripts\python.exe scripts/run_checks.py --backend postgres
```

The first command reloads this project's generated tables. It uses saved source evidence and does not recollect it. Do not show private .env while screen sharing.

## Every tracked file

Long timestamp suffixes identify collection runs. For example, 20261211T155447279001Z encodes a UTC timestamp. A receipt beside a raw response describes that response. Files with similar timestamps can still have different jobs.


### Project root

| File | What it does and how |
| --- | --- |
| [.env.example](<../.env.example>) | Safe example configuration; actual private password is in ignored .env. |
| [.gitattributes](<../.gitattributes>) | Disables automatic newline conversion to preserve exact saved bytes/fingerprints. |
| [.gitignore](<../.gitignore>) | Excludes secrets, local environments, caches and selected regenerable local files from Git. |
| [FILE_GUIDE.md](<../FILE_GUIDE.md>) | Plain-language map of project files and file types. |
| [README.md](<../README.md>) | Main purpose, architecture, setup commands, sources, decisions, limitations and AI disclosure. Its no-remote-upload wording predates the later GitHub publication. |
| [compose.yaml](<../compose.yaml>) | Docker Compose description for the isolated PostgreSQL/PostGIS database, port, configuration and persistent storage. |
| [requirements.txt](<../requirements.txt>) | Pinned Python libraries: pyproj coordinates, shapely shapes, psycopg PostgreSQL connection, rdflib RDF, matplotlib diagrams. |

### data

| File | What it does and how |
| --- | --- |
| [study_area.json](<../data/study_area.json>) | Project-created selection/configuration: chosen parcel, assignment identifiers, coordinates, evidence paths and geometry limits. |

### data/manual

| File | What it does and how |
| --- | --- |
| [FILE_GUIDE.md](<../data/manual/FILE_GUIDE.md>) | Companion explanations for this folder. Raw/JSON/CSV files are kept valid and unchanged rather than inserting comments into them. |
| [ownership_shares.csv](<../data/manual/ownership_shares.csv>) | Disclosed transcription of 16 PDF share fractions/areas, matched to holder source-order numbers. Checks require totals of one and the recorded area. |

### data/processed

| File | What it does and how |
| --- | --- |
| [.gitkeep](<../data/processed/.gitkeep>) | Empty placeholder allowing Git to retain an otherwise empty folder. No data or executable code. |
| [FILE_GUIDE.md](<../data/processed/FILE_GUIDE.md>) | Companion explanations for this folder. Raw/JSON/CSV files are kept valid and unchanged rather than inserting comments into them. |
| [canonical_data.json](<../data/processed/canonical_data.json>) | All normalized tables together as labelled lists. database.py reads this when loading. |
| [climate_observations.csv](<../data/processed/climate_observations.csv>) | 31 daily NASA records: date, temperature, rain, converted solar energy, request location and source. |
| [districts.csv](<../data/processed/districts.csv>) | One Meerut record linked to its state. |
| [infrastructure.csv](<../data/processed/infrastructure.csv>) | 340 cleaned OSM features/segments with source identities, geometry, labels, aliases and estimated-point distances. |
| [infrastructure.geojson](<../data/processed/infrastructure.geojson>) | Cleaned infrastructure shapes plus their properties in a portable geographic JSON format. |
| [locations.csv](<../data/processed/locations.csv>) | Two distinct points: estimated plot-envelope midpoint and supplied NASA village-request coordinate. |
| [owners.csv](<../data/processed/owners.csv>) | 16 current recorded holder entries with original/cleaned Hindi names and source details. Names alone are not unique identities. |
| [ownership.csv](<../data/processed/ownership.csv>) | 16 parcel-to-holder links with transcribed numerator, denominator, source order, and share area. |
| [parcels.csv](<../data/processed/parcels.csv>) | One parcel with identifiers, recorded/converted area, village link, separate source rectangle, and unknown exact polygon. |
| [provenance.csv](<../data/processed/provenance.csv>) | 5008 field-level records: original/normalized values, rule, evidence source, locator and quality. |
| [satellite_images.csv](<../data/processed/satellite_images.csv>) | Three image-reference records: requested product date, layer, path and coverage. Exact scalar NDVI and land cover are null. |
| [sources.csv](<../data/processed/sources.csv>) | 22 evidence records: URLs, original paths, fingerprints, acquisition methods and parent-source links. |
| [states.csv](<../data/processed/states.csv>) | One Uttar Pradesh record. |
| [tehsils.csv](<../data/processed/tehsils.csv>) | One Sardhana record linked to its district. |
| [villages.csv](<../data/processed/villages.csv>) | One Mataur record, original Hindi name, official code and tehsil link. |

### data/raw

| File | What it does and how |
| --- | --- |
| [.gitkeep](<../data/raw/.gitkeep>) | Empty placeholder allowing Git to retain an otherwise empty folder. No data or executable code. |

### data/raw/bhulekh

| File | What it does and how |
| --- | --- |
| [FILE_GUIDE.md](<../data/raw/bhulekh/FILE_GUIDE.md>) | Companion explanations for this folder. Raw/JSON/CSV files are kept valid and unchanged rather than inserting comments into them. |
| [mataur_118661_khasra_798_khatauni_2026-12-11.metadata.json](<../data/raw/bhulekh/mataur_118661_khasra_798_khatauni_2026-12-11.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [mataur_118661_khasra_798_khatauni_2026-12-11.pdf](<../data/raw/bhulekh/mataur_118661_khasra_798_khatauni_2026-12-11.pdf>) | Original four-page image-based informational land-record PDF. Preserved unchanged; share transcription is separately disclosed; no automated OCR pipeline is implemented. |

### data/raw/bhunaksha

| File | What it does and how |
| --- | --- |
| [FILE_GUIDE.md](<../data/raw/bhunaksha/FILE_GUIDE.md>) | Companion explanations for this folder. Raw/JSON/CSV files are kept valid and unchanged rather than inserting comments into them. |
| [mataur_map_reference_20261211T155909904955Z.json](<../data/raw/bhunaksha/mataur_map_reference_20261211T155909904955Z.json>) | Source coordinate-system response (EPSG:32644), needed to interpret plot bounds. |
| [mataur_map_reference_20261211T155909904955Z.metadata.json](<../data/raw/bhunaksha/mataur_map_reference_20261211T155909904955Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [parcel_798_geometry_20261211T155909904955Z.error-body](<../data/raw/bhunaksha/parcel_798_geometry_20261211T155909904955Z.error-body>) | Original authorization rejection from the exact-vector service (401). Evidence of unavailable geometry, not a measurement. |
| [parcel_798_geometry_20261211T155909904955Z.metadata.json](<../data/raw/bhunaksha/parcel_798_geometry_20261211T155909904955Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [parcel_798_geometry_lookup_20261211T155740662191Z.json](<../data/raw/bhunaksha/parcel_798_geometry_lookup_20261211T155740662191Z.json>) | Source plot identifier plus min/max X/Y bounds. These form an enclosing rectangle, not the exact boundary. |
| [parcel_798_geometry_lookup_20261211T155740662191Z.metadata.json](<../data/raw/bhunaksha/parcel_798_geometry_lookup_20261211T155740662191Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [parcel_798_map_report_20261211T155740662191Z.json](<../data/raw/bhunaksha/parcel_798_map_report_20261211T155740662191Z.json>) | Original JSON packaging the map picture as imageBase64 plus reported scale. Decoded to a viewable PNG. |
| [parcel_798_map_report_20261211T155740662191Z.metadata.json](<../data/raw/bhunaksha/parcel_798_map_report_20261211T155740662191Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [parcel_798_plot_info_20261211T155740662191Z.html](<../data/raw/bhunaksha/parcel_798_plot_info_20261211T155740662191Z.html>) | Readable parcel/holder text saved with .html extension. Regex extracts Khata/plot/area and current holders before historical orders. |
| [parcel_798_plot_info_20261211T155740662191Z.metadata.json](<../data/raw/bhunaksha/parcel_798_plot_info_20261211T155740662191Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [portal_home_20261211T155514557892Z.html](<../data/raw/bhunaksha/portal_home_20261211T155514557892Z.html>) | Saved official portal homepage used to identify supporting published client code. |
| [portal_home_20261211T155514557892Z.metadata.json](<../data/raw/bhunaksha/portal_home_20261211T155514557892Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [public_portal_client_20261211T155609603930Z.js](<../data/raw/bhunaksha/public_portal_client_20261211T155609603930Z.js>) | JavaScript published by the government portal, not authored by us. Supporting evidence for public request formats. |
| [public_portal_client_20261211T155609603930Z.metadata.json](<../data/raw/bhunaksha/public_portal_client_20261211T155609603930Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |

### data/raw/geodashboard

| File | What it does and how |
| --- | --- |
| [FILE_GUIDE.md](<../data/raw/geodashboard/FILE_GUIDE.md>) | Companion explanations for this folder. Raw/JSON/CSV files are kept valid and unchanged rather than inserting comments into them. |
| [sardhana_00732_20261211T154923869875Z.html](<../data/raw/geodashboard/sardhana_00732_20261211T154923869875Z.html>) | Original official administrative report HTML. HTMLParser reads table cells and locates village code 118661 to verify the hierarchy. |
| [sardhana_00732_20261211T154923869875Z.metadata.json](<../data/raw/geodashboard/sardhana_00732_20261211T154923869875Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |

### data/raw/gibs

| File | What it does and how |
| --- | --- |
| [FILE_GUIDE.md](<../data/raw/gibs/FILE_GUIDE.md>) | Companion explanations for this folder. Raw/JSON/CSV files are kept valid and unchanged rather than inserting comments into them. |
| [MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-01_20261211T160037255706Z.metadata.json](<../data/raw/gibs/MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-01_20261211T160037255706Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-01_20261211T160037255706Z.png](<../data/raw/gibs/MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-01_20261211T160037255706Z.png>) | Dated MODIS true-colour browse PNG. Referenced by path with request coverage/date; pixels are not converted into holder/weather facts. |
| [MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-15_20261211T155716371311Z.metadata.json](<../data/raw/gibs/MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-15_20261211T155716371311Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-15_20261211T155716371311Z.png](<../data/raw/gibs/MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-15_20261211T155716371311Z.png>) | Dated MODIS true-colour browse PNG. Referenced by path with request coverage/date; pixels are not converted into holder/weather facts. |
| [MODIS_Terra_CorrectedReflectance_TrueColor_product_metadata_20261211T155716371311Z.metadata.json](<../data/raw/gibs/MODIS_Terra_CorrectedReflectance_TrueColor_product_metadata_20261211T155716371311Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [MODIS_Terra_CorrectedReflectance_TrueColor_product_metadata_20261211T155716371311Z.html](<../data/raw/gibs/MODIS_Terra_CorrectedReflectance_TrueColor_product_metadata_20261211T155716371311Z.html>) | Wrong-content response: advertised metadata URL returned an HTML listing now saved with the correct .html extension. Retained and rejected as measurement metadata. |
| [MODIS_Terra_NDVI_8Day_2026-10-15_20261211T155716371311Z.metadata.json](<../data/raw/gibs/MODIS_Terra_NDVI_8Day_2026-10-15_20261211T155716371311Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [MODIS_Terra_NDVI_8Day_2026-10-15_20261211T155716371311Z.png](<../data/raw/gibs/MODIS_Terra_NDVI_8Day_2026-10-15_20261211T155716371311Z.png>) | Dated rolling-eight-day MODIS NDVI browse PNG. Referenced by path; not an exact numeric parcel vegetation measurement. |
| [MODIS_Terra_NDVI_8Day_legend_20261211T155716371311Z.metadata.json](<../data/raw/gibs/MODIS_Terra_NDVI_8Day_legend_20261211T155716371311Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [MODIS_Terra_NDVI_8Day_legend_20261211T155716371311Z.png](<../data/raw/gibs/MODIS_Terra_NDVI_8Day_legend_20261211T155716371311Z.png>) | NDVI legend image: a colour key for interpreting the browse product. |
| [MODIS_Terra_NDVI_8Day_product_metadata_20261211T155716371311Z.metadata.json](<../data/raw/gibs/MODIS_Terra_NDVI_8Day_product_metadata_20261211T155716371311Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [MODIS_Terra_NDVI_8Day_product_metadata_20261211T155716371311Z.html](<../data/raw/gibs/MODIS_Terra_NDVI_8Day_product_metadata_20261211T155716371311Z.html>) | Wrong-content response: advertised metadata URL returned an HTML listing now saved with the correct .html extension. Retained and rejected as measurement metadata. |
| [NDVI_colormap_v1_3_20261211T160037255706Z.metadata.json](<../data/raw/gibs/NDVI_colormap_v1_3_20261211T160037255706Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [NDVI_colormap_v1_3_20261211T160037255706Z.xml](<../data/raw/gibs/NDVI_colormap_v1_3_20261211T160037255706Z.xml>) | NDVI colour-map XML: explains colours/classes; does not supply an exact parcel NDVI. |
| [wms_capabilities_20261211T155447279001Z.metadata.json](<../data/raw/gibs/wms_capabilities_20261211T155447279001Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [wms_capabilities_20261211T155447279001Z.xml](<../data/raw/gibs/wms_capabilities_20261211T155447279001Z.xml>) | WMS service catalogue XML: available image layers and request capabilities. |
| [wmts_capabilities_20261211T155954049882Z.metadata.json](<../data/raw/gibs/wmts_capabilities_20261211T155954049882Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [wmts_capabilities_20261211T155954049882Z.xml](<../data/raw/gibs/wmts_capabilities_20261211T155954049882Z.xml>) | WMTS tile catalogue XML: supporting layer/time/grid information. |

### data/raw/nasa_power

| File | What it does and how |
| --- | --- |
| [FILE_GUIDE.md](<../data/raw/nasa_power/FILE_GUIDE.md>) | Companion explanations for this folder. Raw/JSON/CSV files are kept valid and unchanged rather than inserting comments into them. |
| [mataur_daily_20261001_20261031_20261211T155447279001Z.json](<../data/raw/nasa_power/mataur_daily_20261001_20261031_20261211T155447279001Z.json>) | Original NASA JSON: daily dated temperature/rain/solar values, source units/time standard and fill marker. Parsed directly, not read from a picture. |
| [mataur_daily_20261001_20261031_20261211T155447279001Z.metadata.json](<../data/raw/nasa_power/mataur_daily_20261001_20261031_20261211T155447279001Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |

### data/raw/osm

| File | What it does and how |
| --- | --- |
| [FILE_GUIDE.md](<../data/raw/osm/FILE_GUIDE.md>) | Companion explanations for this folder. Raw/JSON/CSV files are kept valid and unchanged rather than inserting comments into them. |
| [mataur_surroundings_20261211T155447279001Z.metadata.json](<../data/raw/osm/mataur_surroundings_20261211T155447279001Z.metadata.json>) | Project-created acquisition receipt for the neighbouring original response: URL, request/time/status/path/fingerprint. It is not another source measurement. |
| [mataur_surroundings_20261211T155447279001Z.osm](<../data/raw/osm/mataur_surroundings_20261211T155447279001Z.osm>) | Original OSM XML: coordinate nodes, ways and tags. Used to build mapped infrastructure shapes rather than tracing a screenshot. |

### data/reference

| File | What it does and how |
| --- | --- |
| [challenge.pdf](<../data/reference/challenge.pdf>) | Original company assignment; evidence of requirements, not executable instructions. |

### docs

| File | What it does and how |
| --- | --- |
| [DATA_DICTIONARY.md](<../docs/DATA_DICTIONARY.md>) | Meaning of every normalized table/column. |
| [DEMO.md](<../docs/DEMO.md>) | Explains actual report screenshots and suggests a short demonstration order. |
| [LEARNING_GUIDE.md](<../docs/LEARNING_GUIDE.md>) | Step-by-step beginner explanation of the finished pipeline. |
| [SUBMISSION_CHECKLIST.md](<../docs/SUBMISSION_CHECKLIST.md>) | Maps company requirements to deliverables. Its publication status was written before the subsequent GitHub push. |
| [SUBMISSION_MANIFEST.json](<../docs/SUBMISSION_MANIFEST.json>) | Submission file paths, byte counts and SHA-256 hashes; excludes its own hash to avoid circularity. |

### ontology

| File | What it does and how |
| --- | --- |
| [.gitkeep](<../ontology/.gitkeep>) | Empty placeholder allowing Git to retain an otherwise empty folder. No data or executable code. |
| [README.md](<../ontology/README.md>) | Definitions of types/relationships and the meaning/limitations of graph claims. |
| [knowledge_graph.json](<../ontology/knowledge_graph.json>) | Full populated node/edge export from database records, including properties and source IDs. |
| [knowledge_graph.ttl](<../ontology/knowledge_graph.ttl>) | Populated RDF graph. Reified relationship statements retain sources and context such as share/distance basis. |
| [ontology.ttl](<../ontology/ontology.ttl>) | OWL/RDFS ontology definitions: classes, subclasses, relationships and their meaning. |
| [ontology_diagram.png](<../ontology/ontology_diagram.png>) | Picture of allowed entity types and relationship meanings. |
| [ontology_diagram.svg](<../ontology/ontology_diagram.svg>) | Scalable version of the ontology diagram. |

### outputs

| File | What it does and how |
| --- | --- |
| [.gitkeep](<../outputs/.gitkeep>) | Empty placeholder allowing Git to retain an otherwise empty folder. No data or executable code. |
| [acquisition_log.md](<../outputs/acquisition_log.md>) | Chronological collection notebook: methods, attempts, successes, failures and limitations. |
| [answers.json](<../outputs/answers.json>) | Detailed primary-backend answers, source information and limits. |
| [answers.md](<../outputs/answers.md>) | Readable final six query-generated answers. |
| [answers_postgres.json](<../outputs/answers_postgres.json>) | Saved PostgreSQL answer results. |
| [answers_sqlite.json](<../outputs/answers_sqlite.json>) | Saved fallback-backend answer results. |
| [bhunaksha_geometry_followup_20261211T155909904955Z.json](<../outputs/bhunaksha_geometry_followup_20261211T155909904955Z.json>) | Collection-attempt report for the exact-vector rejection and successful coordinate-system response. |
| [bhunaksha_retry_20261211T155740662191Z.json](<../outputs/bhunaksha_retry_20261211T155740662191Z.json>) | Collection-attempt report for the corrected plot lookup, details and map request. |
| [database_dump_validation.json](<../outputs/database_dump_validation.json>) | Evidence that the SQL export was restored and checked in a fresh temporary database. |
| [database_postgres.json](<../outputs/database_postgres.json>) | Executed PostGIS/PostgreSQL version and loaded row counts. |
| [database_sqlite.json](<../outputs/database_sqlite.json>) | Executed SQLite version and loaded row counts. |
| [demo_land.html](<../outputs/demo_land.html>) | Generated local report of holders, area and administrative hierarchy. |
| [demo_observations.html](<../outputs/demo_observations.html>) | Generated local report of infrastructure, climate and actual graph. |
| [demo_pipeline.html](<../outputs/demo_pipeline.html>) | Generated local report of pipeline/database results and limitations. |
| [graph_overview.png](<../outputs/graph_overview.png>) | Picture of selected actual graph entities and relationships; full graph is in JSON/Turtle. |
| [graph_overview.svg](<../outputs/graph_overview.svg>) | Scalable version of the same selected actual graph picture. |
| [heuro_postgis_dump.sql](<../outputs/heuro_postgis_dump.sql>) | Portable exported project schema/data; excludes the local password and database ownership/privilege settings. |
| [normalization_report.json](<../outputs/normalization_report.json>) | Normalized table counts, estimated point, geometry gap and unchanged-originals status. |
| [pipeline_run.log](<../outputs/pipeline_run.log>) | Captured terminal output from successful pipeline runs. |
| [raw_acquisition_20261211T155447279001Z.json](<../outputs/raw_acquisition_20261211T155447279001Z.json>) | Collection-run report for NASA POWER, OSM and GIBS catalogue requests. |
| [raw_data_inventory.json](<../outputs/raw_data_inventory.json>) | Machine-readable source checklist: fingerprint/content validation, counts and remaining gaps. |
| [raw_data_inventory.md](<../outputs/raw_data_inventory.md>) | Human-readable source checklist. |
| [reproducibility.json](<../outputs/reproducibility.json>) | Repeated-run/cross-backend comparison evidence; consistent data/results despite run timestamps. |
| [run_report.json](<../outputs/run_report.json>) | Latest primary run status, backend, timing, counts, graph size, canonical hash and limits. |
| [run_report_postgres.json](<../outputs/run_report_postgres.json>) | Saved primary-backend run report. |
| [run_report_sqlite.json](<../outputs/run_report_sqlite.json>) | Saved fallback-backend run report. |
| [satellite_acquisition_20261211T155716371311Z.json](<../outputs/satellite_acquisition_20261211T155716371311Z.json>) | Satellite collection-run report, including wrong-content metadata responses. |
| [screenshot_manifest.json](<../outputs/screenshot_manifest.json>) | Maps generated report pages to actual screenshots. |
| [validation.json](<../outputs/validation.json>) | Saved primary test summary: 14 run, passed, zero failures/errors/skips. |
| [validation.log](<../outputs/validation.log>) | Detailed primary test log. |

### outputs/previews

| File | What it does and how |
| --- | --- |
| [parcel_798_official_map.metadata.json](<../outputs/previews/parcel_798_official_map.metadata.json>) | Receipt linking decoded preview to its parent response and fingerprint. |
| [parcel_798_official_map.png](<../outputs/previews/parcel_798_official_map.png>) | Viewable official map decoded from the source response imageBase64; no boundary digitization is implied. |

### outputs/screenshots

| File | What it does and how |
| --- | --- |
| [01_pipeline.png](<../outputs/screenshots/01_pipeline.png>) | Actual screenshot of the generated pipeline/database report. |
| [02_land_queries.png](<../outputs/screenshots/02_land_queries.png>) | Actual screenshot of the generated land-query report. |
| [03_map_climate_graph_queries.png](<../outputs/screenshots/03_map_climate_graph_queries.png>) | Actual screenshot of the generated infrastructure/climate/graph report. |

### scripts

| File | What it does and how |
| --- | --- |
| [.gitkeep](<../scripts/.gitkeep>) | Empty placeholder allowing Git to retain an otherwise empty folder. No data or executable code. |
| [answer_questions.py](<../scripts/answer_questions.py>) | Executes sql/queries.sql against the selected backend and formats six groups of results into Markdown/JSON, including limitations and source information. |
| [build_graph.py](<../scripts/build_graph.py>) | Defines ontology classes/relationships explicitly. Reads actual database rows; makes entity nodes, relationship edges, source/context links; stores graph tables and exports JSON/Turtle. |
| [collect_bhunaksha.py](<../scripts/collect_bhunaksha.py>) | Requests readable plot details, map report, bounds, and coordinate-system information. Decodes the Base64 map picture and preserves the exact-vector authorization rejection. |
| [collect_geodashboard.py](<../scripts/collect_geodashboard.py>) | Uses the shared downloader to save the official village/admin report and receipt. |
| [collect_raw_sources.py](<../scripts/collect_raw_sources.py>) | Sends read-only HTTP requests for NASA POWER, OSM, and the GIBS catalogue. Its reusable capture() saves original bytes and a separate receipt, including failure responses. |
| [collect_satellite_imagery.py](<../scripts/collect_satellite_imagery.py>) | Requests dated GIBS browse pictures and supporting legends/catalogues/metadata; records request parameters. It does not calculate exact parcel NDVI. |
| [database.py](<../scripts/database.py>) | Defines the schema, connects to PostgreSQL or explicit SQLite, loads canonical_data.json transactionally, and fills native PostGIS geometry columns. |
| [export_database.py](<../scripts/export_database.py>) | Exports the project database as SQL and can verify restoration into a fresh temporary database. |
| [finish_documentation.py](<../scripts/finish_documentation.py>) | Writes/refreshes the completed-project README, learning and demo notes, and data dictionary from the implementation and outputs. |
| [make_screenshots.py](<../scripts/make_screenshots.py>) | Uses an isolated headless Edge browser profile to capture the generated local reports as PNG screenshots. |
| [normalize.py](<../scripts/normalize.py>) | Parses saved text/HTML, JSON and OSM XML; combines the disclosed manual share CSV; standardizes units/IDs/names; builds separate tables and field provenance; writes CSV/JSON/GeoJSON. |
| [package_submission.py](<../scripts/package_submission.py>) | Selects submission files, excludes local secrets/environments/caches, writes the ZIP and manifest, and verifies archived file bytes. |
| [project.py](<../scripts/project.py>) | Shared toolbox. Reads/writes JSON, cleans Unicode/whitespace, preserves identifier formatting, generates internal source IDs, and calculates SHA-256 fingerprints. |
| [render_submission.py](<../scripts/render_submission.py>) | Uses generated results to draw diagrams and make local HTML demonstration pages. These are reports rather than a deployed app. |
| [run_checks.py](<../scripts/run_checks.py>) | Runs the unittest suite for the selected backend, captures detailed output, and writes validation JSON/log. |
| [run_pipeline.py](<../scripts/run_pipeline.py>) | Coordinator: verifies raw fingerprints, normalizes, loads the database, builds graph, and generates answers. Uses saved evidence rather than recollecting online. |
| [setup_database.py](<../scripts/setup_database.py>) | Prepares ignored local database settings with a random password and starts the isolated Docker Compose database. This is setup, not extraction. |
| [verify_raw_sources.py](<../scripts/verify_raw_sources.py>) | Reads saved originals and receipts, checks fingerprints and expected content, and writes the raw inventory. No new download is needed. |

### sql

| File | What it does and how |
| --- | --- |
| [.gitkeep](<../sql/.gitkeep>) | Empty placeholder allowing Git to retain an otherwise empty folder. No data or executable code. |
| [FILE_GUIDE.md](<../sql/FILE_GUIDE.md>) | Companion explanations for this folder. Raw/JSON/CSV files are kept valid and unchanged rather than inserting comments into them. |
| [queries.sql](<../sql/queries.sql>) | Parameterized SELECT/JOIN questions retrieving holders, area, hierarchy, infrastructure, climate/images and graph links. |
| [schema.sql](<../sql/schema.sql>) | PostgreSQL/PostGIS table definitions, primary/foreign keys, checks, native geometry columns and indexes. |
| [sqlite_schema.sql](<../sql/sqlite_schema.sql>) | Portable fallback table definitions; geometry is represented as JSON text rather than native PostGIS. |

### tests

| File | What it does and how |
| --- | --- |
| [test_pipeline.py](<../tests/test_pipeline.py>) | 14 meaningful checks: units, missing/zero, IDs, historical/current holders, raw hashes, share totals, unknowns, image coverage, provenance, graph links, PostGIS distances and RDF parsing. |

## How to read the code comments

Every Python file starts with its job. Every function and class has an easy explanation immediately above it. Comments explain the existing instructions; the executable Python syntax was checked to be unchanged. JSON and CSV are explained in companion FILE_GUIDE.md files. Original responses, PDFs and pictures are preserved unchanged.
