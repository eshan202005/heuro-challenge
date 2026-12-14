# Heuro: Data Normalization and Knowledge Graph Challenge

A reproducible study of **Mataur village (118661), Khasra 798**, combining public land records, mapped infrastructure, NASA climate, and satellite browse references. The project preserves original evidence, separates entities into canonical tables, and generates all six required answers from database queries.

> New to coding? Start with [the learning walkthrough](docs/LEARNING_GUIDE.md), [the file guide](FILE_GUIDE.md), and comments inside `scripts/*.py`. JSON and raw downloads remain unchanged; companion notes explain them.

## Delivered and verified

- Working **PostgreSQL 17 / PostGIS 3.5** implementation, with an isolated local Docker service and native spatial columns/indexes.
- Separate normalized CSV tables, canonical JSON, and infrastructure GeoJSON.
- Field-level provenance: 5008 transformations linked to 22 source/transcription records.
- Ontology specification and diagram; actual graph with 412 nodes and 810 edges, exported as RDF/Turtle and JSON.
- Six query-generated answers: [readable results](outputs/answers.md) and [complete JSON](outputs/answers.json).
- 14 passing primary-backend checks; source integrity, current ownership, units, unknown values, provenance, graph links, and independently recomputed native PostGIS distances.
- Demonstration [screenshots](outputs/screenshots/) and local generated report pages. Screenshots satisfy the assignment's screenshot-or-recording option.
- Portable SQLite fallback, also executed and checked; PostGIS remains the primary demonstrated backend.

The exact vector polygon and scalar parcel NDVI remain unavailable; see the limitations below. Missing values have not been fabricated.

## Quick start: Windows PowerShell

Use Python 3.14 and Docker Desktop. This project was tested with Python 3.14.7. Open a fresh terminal after changing Python's PATH. Activation is optional; the explicit environment executable below avoids activation-policy issues.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/setup_database.py
.\.venv\Scripts\python.exe scripts/run_pipeline.py --backend postgres
.\.venv\Scripts\python.exe scripts/run_checks.py --backend postgres
.\.venv\Scripts\python.exe scripts/render_submission.py
```

Run these commands **from the repository root**. `setup_database.py` creates a random local password in ignored `.env`, then starts only this project's `heuro-task` Compose service on **127.0.0.1:5439**. It does not stop or modify unrelated containers. Copying `.env.example` is optional. Keep `.env` private.

To rerun the already configured project:

```powershell
.\.venv\Scripts\python.exe scripts/run_pipeline.py --backend postgres
```

The run reads saved evidence without network access, recreates generated tables in the dedicated `heuro` schema inside a transaction, rebuilds the graph, and queries all six answers. Original data is never overwritten. Repeated runs do not duplicate records.

To stop/start only the project's database:

```powershell
docker compose -p heuro-task stop db
docker compose -p heuro-task start db
```

Portable fallback when Docker is unavailable:

```powershell
.\.venv\Scripts\python.exe scripts/run_pipeline.py --backend sqlite
.\.venv\Scripts\python.exe scripts/run_checks.py --backend sqlite
```

SQLite stores the same entities/edges in `outputs/heuro.sqlite`, with geometry encoded as GeoJSON. Its native-PostGIS-only test is skipped. Selecting a backend is explicit; the program does not silently claim SQLite is PostGIS.

## Folder map

```text
data/raw/            Unchanged source responses plus acquisition receipts
data/reference/      Original supplied company brief
data/manual/         Disclosed, checked share transcription from the source PDF
data/processed/      Generated CSV, canonical JSON, and GeoJSON tables
scripts/             Commented collection, normalization, database, graph, query, demo tools
sql/                 PostGIS schema, SQLite schema, and the six answer queries
ontology/            Definitions, diagrams, populated graph JSON and Turtle
tests/               Meaningful normalization/evidence/database checks
docs/                Beginner walkthrough, data dictionary, demo/submission notes
outputs/             Generated answers, validation, screenshots, and database dump
```

## Sources and acquisition

The fixed study area and candidate parcel identifiers came from the company brief, saved unchanged in `data/reference/challenge.pdf`. State 09 remains assignment-provided; the village/district/tehsil were checked against the official report and map selectors.

| Source | Evidence and method | Outcome |
| --- | --- | --- |
| [UP Bhulekh](https://upbhulekh.gov.in/) | Public UI: Meerut 138 -> Sardhana 00732 -> Mataur 118661 -> current Khatauni -> 798 -> Download PDF | Original four-page informational extract preserved |
| [UP BhuNaksha](https://upbhunaksha.gov.in/) | Public plot lookup/info, map report, and map reference services documented in the published client | Readable holder details, official map image, bounds, EPSG:32644 captured; exact vector service returned 401 |
| [UP GeoDashboard](https://upbhulekh.gov.in/GeoDashboard/public_report?distCode=138&tehsilCode=00732) | Saved exact supplied report HTML; checked complete Mataur row | Official village/admin verification |
| [NASA POWER](https://power.larc.nasa.gov/) | Supplied daily API request at 29.1378,77.7162 for 2026-10-01 through 2026-10-31 | 31 nonmissing records for each of three parameters |
| [OpenStreetMap](https://www.openstreetmap.org/#map=15/29.1378/77.7162) | Read-only map API export, bbox 77.6762,29.0978,77.7562,29.1778 | Roads, rail, stations, and waterways; source OSM identities and geometry preserved |
| [NASA GIBS](https://nasa-gibs.github.io/gibs-api-docs/access-basics/) | WMS/WMTS catalogues; dated true-colour/NDVI browse PNGs; legend and colour-map XML | Three dated reference images; exact scalar parcel NDVI remains null |

GIBS was selected from the assignment's AppEEARS/GIBS alternatives. Optional Bhuvan was not used. OSM attribution: **OpenStreetMap contributors**, under [ODbL](https://www.openstreetmap.org/copyright).

Every raw response has a receipt recording URL, request details where applicable, access time, local path, and SHA-256. See [chronological acquisition notes](outputs/acquisition_log.md) and [raw inventory](outputs/raw_data_inventory.md). Twenty original response fingerprints were checked. One authorization error and two incorrectly served metadata responses are retained as failure evidence, not measurements.

To collect new timestamped snapshots (not necessary to reproduce the submitted processing):

```powershell
.\.venv\Scripts\python.exe scripts/collect_geodashboard.py
.\.venv\Scripts\python.exe scripts/collect_raw_sources.py
.\.venv\Scripts\python.exe scripts/collect_satellite_imagery.py
.\.venv\Scripts\python.exe scripts/collect_bhunaksha.py
```

## Extraction and normalization rules

1. **Preserve originals.** The image-based Bhulekh PDF stays unchanged. The separately captured public BhuNaksha text supplies machine-readable current-holder details. Historical orders are excluded from the current-holder section.
2. **Disclose manual work.** The 16 ownership fractions/area shares were transcribed from Bhulekh PDF page 1 into `data/manual/ownership_shares.csv`, using the source's numbered order. Checks require fractions to total one, each share area to match its fraction, and all share areas to equal the recorded parcel area. The transcription links back to its parent PDF source.
3. **Keep scripts and IDs.** Hindi names remain in Devanagari; original strings are preserved. NFC Unicode, invisible-joiner removal, and whitespace normalization are documented. Latin owner names remain null rather than guessed. IDs such as 00732 and 00155 stay text. Khasra subdivisions like 798/1 retain their separator.
4. **Use explicit aliases.** The study alias मटौर/MATAUR maps to canonical Mataur. Relevant OSM source `ref=NH334` becomes NH-334 and source `ref:old=NH58` becomes NH-58 on that feature. No unrelated roads are merged just because their labels match.
5. **Standardize units.** Hectares are multiplied by 10,000 for square metres, using Decimal during conversion. Unknown bigha conversions are rejected unless a local factor is provided. NASA solar MJ/m²/day is divided by 3.6 for daily kWh/m². NASA Celsius and daily rainfall values are preserved with their interval context.
6. **Keep missing distinct from zero.** NASA's source fill marker -999.0 becomes null; real zero rainfall stays zero. NASA LST and original dates/units remain traceable.
7. **Avoid duplicate entities.** Ownership is many-to-many. People are not merged by equal names; source row identity is preserved. Infrastructure uses OSM type+ID, retaining separate segments. Primary/unique keys and transactional reloads prevent repeated-run duplicates.
8. **Label geographic estimates.** The source EPSG:32644 plot-envelope midpoint is transformed to WGS84 for a labelled estimated reference point. It is not a surveyed centroid. Distances are minimum straight-line distances in EPSG:32644 from this estimated point to mapped geometry, independently checked in PostGIS. ‘Near’ means <= 5,000 metres within the captured OSM window.
9. **Do not invent satellite metrics.** GIBS browse RGB images and legends are references. Scalar parcel NDVI and land-cover class remain null. A 512-pixel output does not create finer satellite resolution.

## Canonical model and provenance

| Table | Records |
| --- | ---: |
| `sources` | 22 |
| `states` | 1 |
| `districts` | 1 |
| `tehsils` | 1 |
| `villages` | 1 |
| `locations` | 2 |
| `parcels` | 1 |
| `owners` | 16 |
| `ownership` | 16 |
| `infrastructure` | 340 |
| `climate_observations` | 31 |
| `satellite_images` | 3 |
| `provenance` | 5008 |

`ownership` connects parcels and holders, with fractions. Administrative tables form a hierarchy. `locations` distinguishes estimated parcel reference from the climate-request coordinate. `sources` and `provenance` preserve field-level lineage: original value, normalized value, transformation rule, source, locator, and quality.

The primary PostGIS database additionally stores native geometry columns, spatial indexes, reference points, image footprints, and the **separate source envelope**. The exact parcel polygon column remains SQL NULL. See [schema](sql/schema.sql), [data dictionary](docs/DATA_DICTIONARY.md), and [processed-file notes](data/processed/FILE_GUIDE.md).

## Ontology and knowledge graph

The ontology defines Parcel, Owner, administrative areas, Location, Infrastructure subclasses, ClimateObservation, SatelliteImage, and Source. Relationships include owned_by, located_in, near, has_climate_observation, observed_in, sampled_at, reference_location, and derived_from. Khasra is a scalar identifier scoped by village rather than a separate class in this small model.

The populated graph is built **from database records**, not manually drawn facts. Ownership links represent current recorded holders; source and approximate-distance context travel with claims. The diagram is a selected view; complete exports contain all included nodes/edges.

- [Ontology meaning and design decisions](ontology/README.md)
- [Ontology definition](ontology/ontology.ttl) and [diagram](ontology/ontology_diagram.png)
- [Knowledge graph JSON](ontology/knowledge_graph.json) and [RDF/Turtle](ontology/knowledge_graph.ttl)
- [Selected actual relationship diagram](outputs/graph_overview.png)

PostgreSQL graph tables plus portable RDF were chosen to keep this one-parcel system small and explainable; Neo4j is unnecessary.

## Six generated answers and demonstration

[sql/queries.sql](sql/queries.sql) contains the answer queries. [answer_questions.py](scripts/answer_questions.py) runs them and writes [answers.md](outputs/answers.md) and [answers.json](outputs/answers.json). Source references appear with the detailed results. Climate summaries are SQL aggregates; only their presentation is rounded.

The demonstration pages and screenshots are generated from those outputs, with limitations visible. Open [the demo guide](docs/DEMO.md) for the three screenshots and a suggested 3-5 minute walkthrough. The HTML files are local reports, not a deployed frontend.

## Checks and reproducibility

Run `scripts/run_checks.py --backend postgres` after the pipeline. [Saved results](outputs/validation.json) and [detailed log](outputs/validation.log) show 14 tests passing. Checks include units, identifiers, missing values, historical/current-holder separation, fractions, evidence fingerprints, field provenance, image coverage, graph links, Turtle parsing, and native PostGIS distance recomputation.

[Reproducibility results](outputs/reproducibility.json) record the final repeated runs. Both backends were executed; final primary answer/demo outputs use PostGIS. [The schema](sql/schema.sql) and [database dump](outputs/heuro_postgis_dump.sql) are included. The dump excludes database ownership/privileges and contains no local password.

## Limits

- Exact vector parcel geometry requires source authorization (HTTP 401); no bypass was attempted. A map picture and envelope do not replace the exact polygon. Approximate distances are labelled everywhere they are presented.
- Climate requests and satellite windows use the supplied village reference coordinates, not a sensor at the parcel. Satellite browse images do not support an exact scalar NDVI for this tiny parcel.
- The land record is informational/uncertified and may contain historical annotations; this project reports source entries and does not determine legal title.
- OSM coverage is not exhaustive; relation members can extend beyond the export rectangle. Feature/segment counts are not unique-road counts.
- Two advertised GIBS product-metadata URLs returned HTML directory listings. They are preserved as rejected content; WMTS/colour-map references were obtained separately.

## AI assistance and submission

OpenAI Codex assisted with interpreting the brief, source acquisition, code, normalization/model/ontology design, manual share transcription, tests, diagrams, screenshots, and documentation. Human-readable comments and guides explain the implementation. Original sources and transformations are traceable; unavailable values are explicitly unknown.

The local repository and submission archive contain source code, original/cleaned data, setup/schema/dump, ontology/graph, generated answers, screenshots, and documentation. Local secrets, virtual environments, browser caches, and Git internals are excluded from the archive. The repository is published publicly at https://github.com/eshan202005/heuro-challenge.

## Local repository and archive

The completed project is kept locally and published at https://github.com/eshan202005/heuro-challenge. The generated archive is `submission/heuro-submission.zip`; its local receipt includes its SHA-256.

To rebuild the archive after intentional changes, run `python scripts/package_submission.py` with the project virtual environment. It excludes local secrets, caches, virtual environments, Git internals, and the optional SQLite snapshot, then reads back every archived file to verify its bytes. `docs/SUBMISSION_MANIFEST.json` lists the included files and hashes, excluding its own hash to avoid circularity.

`.gitattributes` disables automatic newline conversion so raw-source fingerprints survive Git checkout. `.env` is ignored; `.env.example` is a safe template.

## Beginner code explanations

Read [the complete project walkthrough](docs/PROJECT_WALKTHROUGH.md) alongside the comments above every Python function/class. Original evidence stays unchanged; JSON, CSV and images have companion explanations.

## GIBS rejected-response filenames

Two advertised product-metadata requests returned HTML directory listings. Their saved filenames now end in `.html` to match the actual content; original bytes and SHA-256 are unchanged. They remain rejected evidence, not product XML. Use the valid WMS/WMTS catalogues and NDVI colour-map XML for supporting metadata. See [the GIBS file guide](data/raw/gibs/FILE_GUIDE.md).
