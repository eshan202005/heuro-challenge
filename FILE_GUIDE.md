# Easy guide to every project file

Data files hold information. Python scripts contain instructions. Output reports explain what happened. This guide is for reading; opening it does not download or change anything.

## Start here

- Open a raw folder's FILE_GUIDE.md to find a plain-language explanation of every file and every top-level JSON label in that folder.
- Open a Python script to see easy comments before its main steps. Python ignores lines starting with #.
- Raw downloads and JSON files are unchanged. The explanatory notes live beside them so files remain valid and source fingerprints still match.

## File types

| Ending | Simple meaning |
| --- | --- |
| .py | Python instructions we wrote |
| .json | Labelled information; can be data, a receipt, a selection, or a report |
| .metadata.json | A receipt describing another file |
| .pdf | A document to view |
| .png | A picture |
| .xml / .osm | Structured text with tags |
| .html | Saved webpage or readable response text |
| .js | Website JavaScript; the saved raw copy came from the portal |
| .md | Readable notes with formatting |
| .error-body | A saved service rejection |
| .pyc | An automatic Python cache file |

## Raw-folder guides

- [bhulekh](data/raw/bhulekh/FILE_GUIDE.md): original data and receipts explained one by one.
- [bhunaksha](data/raw/bhunaksha/FILE_GUIDE.md): original data and receipts explained one by one.
- [geodashboard](data/raw/geodashboard/FILE_GUIDE.md): original data and receipts explained one by one.
- [gibs](data/raw/gibs/FILE_GUIDE.md): original data and receipts explained one by one.
- [nasa_power](data/raw/nasa_power/FILE_GUIDE.md): original data and receipts explained one by one.
- [osm](data/raw/osm/FILE_GUIDE.md): original data and receipts explained one by one.

## data/study_area.json

Our selection card: which village and parcel this small project uses, source references, and location limits. It is project-created, not a government response.

| Label inside the JSON | Easy meaning |
| --- | --- |
| `configuration_kind` | Explains that our project made this selection card. |
| `selected_at_utc` | When we recorded the chosen study parcel. |
| `assignment_identifiers` | The state, district, tehsil, and village identifiers supplied in the assignment. |
| `selected_parcel` | Our chosen parcel and the source evidence or limits recorded for it. |
| `assignment_village_reference_point` | The assignment's approximate village point; it is not a surveyed parcel point. |


Inside `selected_parcel`: `geometry` is null because the exact polygon is unavailable; `source_bounds` is only an enclosing rectangle; `source_crs` tells software how to interpret those rectangle coordinates; `record_evidence`, `source_bounds_evidence`, and `source_crs_evidence` point to the supporting files; `map_preview` points to the picture; `exact_vector_status` explains the authorization refusal.

Inside the village reference point: `latitude` and `longitude` locate the approximate village point from the assignment. Do not silently use it as a surveyed parcel coordinate.

## Python scripts

| File | Instructions it contains |
| --- | --- |
| [collect_geodashboard.py](scripts/collect_geodashboard.py) | Download the official village report and its receipt. |
| [collect_raw_sources.py](scripts/collect_raw_sources.py) | Download climate data, map data, and NASA's image menu. It supplies the reusable capture() helper. |
| [collect_satellite_imagery.py](scripts/collect_satellite_imagery.py) | Read the image menu, order images by date and area, and save their legends and keys. |
| [collect_bhunaksha.py](scripts/collect_bhunaksha.py) | Request plot details and the map, decode its picture, and preserve the exact-boundary access rejection. |
| [verify_raw_sources.py](scripts/verify_raw_sources.py) | Read existing files, check fingerprints and contents, and make the inventory. It uses no network requests. |

Inside the scripts: import brings in a tool; def defines reusable instructions; if makes a choice; for repeats a step; try/except records a failure; return hands a result back; print shows a terminal message. The imports use tools already included with Python.

Several scripts import capture() from collect_raw_sources.py. That means they reuse the same download-and-receipt procedure. The main guard at the bottom runs main() only when that file is executed directly.

## Output files, one by one

### acquisition_log.md

Our chronological notebook of collection steps, successes, and failures. Earlier failed attempts remain documented even after a retry succeeds.

[Open this file](outputs/acquisition_log.md)

### bhunaksha_geometry_followup_20261211T155909904955Z.json

Two additional request receipts: the exact-boundary authorization rejection and the successful coordinate-reference response.

[Open this file](outputs/bhunaksha_geometry_followup_20261211T155909904955Z.json)

This file contains a list of request receipts. Each item describes one attempted request.


### bhunaksha_retry_20261211T155740662191Z.json

Results from retrying the plot lookup, readable details, and map request with the correct plot number.

[Open this file](outputs/bhunaksha_retry_20261211T155740662191Z.json)

| Label inside the JSON | Easy meaning |
| --- | --- |
| `results` | A list of results from the requests in this run. |


### raw_acquisition_20261211T155447279001Z.json

Results from one NASA climate, OpenStreetMap, and image-menu collection run.

[Open this file](outputs/raw_acquisition_20261211T155447279001Z.json)

| Label inside the JSON | Easy meaning |
| --- | --- |
| `run_id` | The timestamp-based label for one collection run. |
| `sources` | The acquisition and check results grouped by source. |


### raw_data_inventory.json

The current machine-readable checklist of source files, fingerprints, content checks, and remaining gaps.

[Open this file](outputs/raw_data_inventory.json)

| Label inside the JSON | Easy meaning |
| --- | --- |
| `generated_at_utc` | When this project report was created, using UTC time. |
| `original_responses_with_matching_fingerprints` | How many saved source replies match their receipt fingerprints. |
| `validation_counts` | Counts of usable replies, authorization rejections, and wrong content. |
| `captures` | The checklist of saved source replies and their check results. |
| `acquisition_checks` | Detailed checks for climate dates, map contents, and holder entries. |
| `remaining_gaps` | Information that is still missing or cannot be claimed from the saved evidence. |
| `optional_sources` | Explains which allowed source alternatives we selected. |


### raw_data_inventory.md

The human-readable version of the current source-file checklist.

[Open this file](outputs/raw_data_inventory.md)

### satellite_acquisition_20261211T155716371311Z.json

Results from an earlier satellite collection run. It includes the two incorrect product-metadata replies. Later catalogue/colour-map captures appear in the full inventory.

[Open this file](outputs/satellite_acquisition_20261211T155716371311Z.json)

| Label inside the JSON | Easy meaning |
| --- | --- |
| `results` | A list of results from the requests in this run. |


### outputs/previews/parcel_798_official_map.metadata.json

Receipt linking the viewable image to its original JSON response and fingerprint.

[Open this file](outputs/previews/parcel_798_official_map.metadata.json)

| Label inside the JSON | Easy meaning |
| --- | --- |
| `file` | The saved file's address inside this project. |
| `representation` | Explains how the viewable map was decoded from the original response. |
| `parent_response` | The original source response that contains this preview's image. |
| `sha256` | A fingerprint used to check whether the file bytes changed; it does not prove the source is true. |
| `reported_scale` | The scale included with the source map image. |
| `decoded_at_utc` | When the text-packaged image was turned into a viewable file. |


### outputs/previews/parcel_798_official_map.png

The official plot picture decoded from the source report's imageBase64 field.

[Open this file](outputs/previews/parcel_798_official_map.png)

## Other files

| File | Easy explanation |
| --- | --- |
| README.md | Main instruction manual: purpose, setup, sources, decisions, commands, and limitations. |
| requirements.txt | Tested versions of extra tools for coordinates, geometry, PostgreSQL, RDF, and diagrams. Acquisition-only scripts still use built-in tools. |
| .gitignore | Tells Git to leave out local environments, caches, and private local settings. |

The `.gitkeep` files in data/raw, data/processed, ontology, outputs, scripts, and sql are empty placeholders. They let Git keep otherwise empty folders. They are not data or working code.

The files `scripts/__pycache__/collect_bhunaksha.cpython-314.pyc` and `scripts/__pycache__/collect_raw_sources.cpython-314.pyc` were generated automatically by Python when modules were imported. They are caches, not code we wrote, and .gitignore excludes them.

The completed processed tables, database schema, ontology, and graph are explained in docs/LEARNING_GUIDE.md and docs/DATA_DICTIONARY.md.

## What the checks mean

A matching fingerprint checks that saved bytes match the capture receipt. It does not prove the source's claims are correct. HTTP 200 says a response arrived; it can still contain the wrong content. HTTP 401 means authorization is required. Unknown exact geometry and scalar parcel NDVI remain unknown.

## Completed pipeline: new files

See [the learning walkthrough](docs/LEARNING_GUIDE.md) for the full finished flow and [the data dictionary](docs/DATA_DICTIONARY.md) for every cleaned column.

| File | Easy job |
| --- | --- |
| scripts/project.py | Shared file, text, JSON, and identifier helpers. |
| scripts/normalize.py | Read evidence and make clean separate tables with field receipts. |
| scripts/database.py | Create/load PostGIS or the explicit SQLite fallback. |
| scripts/setup_database.py | Create local secret settings and start only the project database. |
| scripts/build_graph.py | Read the database and make real nodes/edges plus ontology exports. |
| scripts/answer_questions.py | Run the saved SQL questions and format returned answers. |
| scripts/run_pipeline.py | Repeat the whole saved-data-to-answers flow in one command. |
| scripts/run_checks.py | Run meaningful checks and save their results. |
| scripts/render_submission.py | Draw ontology/graph diagrams and generate local demo reports. |
| scripts/make_screenshots.py | Capture the generated local demo reports with isolated headless Edge. |
| scripts/export_database.py | Export SQL and optionally verify it restores into a fresh empty database. |
| scripts/finish_documentation.py | Refresh the README, learning notes, and field dictionary from completed outputs. |
| tests/test_pipeline.py | Check conversions, unknowns, source integrity, relationships, and native distances. |
| compose.yaml | Describe the isolated local PostgreSQL/PostGIS service and volume. |
| .env.example | Safe example database settings; real random password is in ignored .env. |
| data/reference/challenge.pdf | Unchanged supplied assignment brief. |
| data/manual/ownership_shares.csv | Disclosed transcription of recorded share fractions/areas, with companion notes. |
| outputs/answers.json / answers.md | Complete six generated answers; JSON holds full rows, Markdown is readable. |
| outputs/run_report*.json | Backend, source-integrity result, counts, graph size, run time, canonical fingerprint. |
| outputs/database_*.json | Executed database backend/version and loaded row counts; dump-validation file records a restore check. |
| outputs/validation.json / validation.log | Current primary-backend test summary and detailed log. |
| outputs/reproducibility.json | Repeated-run and cross-backend comparison evidence. |
| outputs/demo_*.html | Offline report pages generated from query outputs. |
| outputs/screenshots/*.png | Actual headless-browser screenshots of those local pages. |
| outputs/screenshot_manifest.json | Which local page produced each screenshot. |
| outputs/graph_overview.png / .svg | Selected actual relationships; complete graph is in ontology JSON/Turtle. |
| outputs/heuro_postgis_dump.sql | Portable SQL export of the dedicated project database, without ownership/privileges or password. |
| ontology/ontology.ttl | Allowed classes and relationship definitions. |
| ontology/knowledge_graph.json / .ttl | Full populated graph from the database. |
| ontology/ontology_diagram.png / .svg | Picture of allowed types and relationships. |

Generated JSON remains valid without inserted comments. Existing raw-folder guides explain each original response and receipt. Cleaned-table labels are explained in data/processed/FILE_GUIDE.md. User secrets, caches, and virtual environments are local-only.

## Final handoff files

- `scripts/package_submission.py`: make the portable ZIP, exclude secrets/caches, and verify every archived file.
- `.gitattributes`: preserve exact snapshot bytes when Git stores/checks out files.
- `docs/SUBMISSION_MANIFEST.json`: list of included files, sizes, and fingerprints; created by the packager.
- `docs/SUBMISSION_CHECKLIST.md`: map the company requirements to actual deliverables.
- `outputs/pipeline_run.log`: actual captured stdout from repeated successful runs.
- `outputs/heuro.sqlite`: optional local SQLite fallback database; regenerate it with the SQLite backend. It is excluded from Git/ZIP because setup and PostGIS dump are provided.
- `submission/heuro-submission.zip`: ready-to-transfer archive; local secrets and environments are excluded.
- `submission/archive_receipt.json`: the ZIP's fingerprint and successful member-verification result.

New `__pycache__/*.pyc` files are automatic Python caches, not extra source programs. The real local password is only in ignored `.env`; the archive contains only `.env.example`.

## Read the commented project

Start with [the complete beginner walkthrough](docs/PROJECT_WALKTHROUGH.md). Every Python file has a plain-language introduction and comments explaining every function/class. [The output guide](outputs/FILE_GUIDE.md) explains generated files. Raw-folder guides explain original data without changing its contents.
