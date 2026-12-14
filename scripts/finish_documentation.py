# BEGINNER READING NOTES
# Writes/refreshes the completed-project README, learning and demo notes, and data dictionary
# from the implementation and outputs.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Write the final README and beginner notes from completed project outputs."""

from pathlib import Path
import re
from project import ROOT, load_json
from database import SCHEMA


# Easy explanation: Write one documentation file, creating its parent folder and keeping a final
# newline.
def write(relative, content):
    path=ROOT/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(content.strip()+"\n",encoding="utf-8")


# Easy explanation: Use completed project results and table definitions to refresh README,
# learning notes, demo notes and the field dictionary.
def main():
    run=load_json(ROOT/"outputs/run_report.json");counts=run["table_counts"];validation=load_json(ROOT/"outputs/validation.json")
    table_rows="\n".join(f"| `{name}` | {count} |" for name,count in counts.items())
    write("README.md",f"""
# Heuro: Data Normalization and Knowledge Graph Challenge

A reproducible study of **Mataur village (118661), Khasra 798**, combining public land records, mapped infrastructure, NASA climate, and satellite browse references. The project preserves original evidence, separates entities into canonical tables, and generates all six required answers from database queries.

> New to coding? Start with [the learning walkthrough](docs/LEARNING_GUIDE.md), [the file guide](FILE_GUIDE.md), and comments inside `scripts/*.py`. JSON and raw downloads remain unchanged; companion notes explain them.

## Delivered and verified

- Working **PostgreSQL 17 / PostGIS 3.5** implementation, with an isolated local Docker service and native spatial columns/indexes.
- Separate normalized CSV tables, canonical JSON, and infrastructure GeoJSON.
- Field-level provenance: {counts['provenance']} transformations linked to {counts['sources']} source/transcription records.
- Ontology specification and diagram; actual graph with {run['graph']['nodes']} nodes and {run['graph']['edges']} edges, exported as RDF/Turtle and JSON.
- Six query-generated answers: [readable results](outputs/answers.md) and [complete JSON](outputs/answers.json).
- {validation['tests_run']} passing primary-backend checks; source integrity, current ownership, units, unknown values, provenance, graph links, and independently recomputed native PostGIS distances.
- Demonstration [screenshots](outputs/screenshots/) and local generated report pages. Screenshots satisfy the assignment's screenshot-or-recording option.
- Portable SQLite fallback, also executed and checked; PostGIS remains the primary demonstrated backend.

The exact vector polygon and scalar parcel NDVI remain unavailable; see the limitations below. Missing values have not been fabricated.

## Quick start: Windows PowerShell

Use Python 3.14 and Docker Desktop. This project was tested with Python 3.14.7. Open a fresh terminal after changing Python's PATH. Activation is optional; the explicit environment executable below avoids activation-policy issues.

```powershell
python -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe scripts/setup_database.py
.\\.venv\\Scripts\\python.exe scripts/run_pipeline.py --backend postgres
.\\.venv\\Scripts\\python.exe scripts/run_checks.py --backend postgres
.\\.venv\\Scripts\\python.exe scripts/render_submission.py
```

Run these commands **from the repository root**. `setup_database.py` creates a random local password in ignored `.env`, then starts only this project's `heuro-task` Compose service on **127.0.0.1:5439**. It does not stop or modify unrelated containers. Copying `.env.example` is optional. Keep `.env` private.

To rerun the already configured project:

```powershell
.\\.venv\\Scripts\\python.exe scripts/run_pipeline.py --backend postgres
```

The run reads saved evidence without network access, recreates generated tables in the dedicated `heuro` schema inside a transaction, rebuilds the graph, and queries all six answers. Original data is never overwritten. Repeated runs do not duplicate records.

To stop/start only the project's database:

```powershell
docker compose -p heuro-task stop db
docker compose -p heuro-task start db
```

Portable fallback when Docker is unavailable:

```powershell
.\\.venv\\Scripts\\python.exe scripts/run_pipeline.py --backend sqlite
.\\.venv\\Scripts\\python.exe scripts/run_checks.py --backend sqlite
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
.\\.venv\\Scripts\\python.exe scripts/collect_geodashboard.py
.\\.venv\\Scripts\\python.exe scripts/collect_raw_sources.py
.\\.venv\\Scripts\\python.exe scripts/collect_satellite_imagery.py
.\\.venv\\Scripts\\python.exe scripts/collect_bhunaksha.py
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
{table_rows}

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

Run `scripts/run_checks.py --backend postgres` after the pipeline. [Saved results](outputs/validation.json) and [detailed log](outputs/validation.log) show {validation['tests_run']} tests passing. Checks include units, identifiers, missing values, historical/current-holder separation, fractions, evidence fingerprints, field provenance, image coverage, graph links, Turtle parsing, and native PostGIS distance recomputation.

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
""")
    write("docs/LEARNING_GUIDE.md","""
# Learn this project in small steps

The project is finished as an implementation. You can learn it without running everything at once.

## 1. Original evidence is the paperwork

Open data/raw and one FILE_GUIDE.md. A source file is what a website returned. Its .metadata.json neighbour is our receipt: where it came from, when it arrived, and its fingerprint. JSON stores labelled information; PDF/PNG hold a document/picture; XML/OSM hold tagged text. Original files are never cleaned in place.

## 2. Normalization makes consistent records

Open scripts/normalize.py, then data/processed/parcels.csv. The script reads original records, keeps codes as text, preserves Hindi, separates current holders from historical orders, converts units, and keeps missing values unknown. It writes separate parcel, owner, ownership, village, infrastructure, observation, and source tables. data/manual/ownership_shares.csv is a disclosed transcription of the PDF's fraction column, not fabricated source data.

## 3. Provenance is a receipt for each cleaned field

Open data/processed/provenance.csv. entity_id says whose field it is; field_name says which fact; original_value and normalized_value show before/after; rule explains the change; source_id links to sources.csv; locator tells you where in that source to check. JSON values inside these CSV cells are intentional: they preserve whether a value was text, numeric, or null.

## 4. The database is an organized cupboard

Open sql/schema.sql and scripts/database.py. Tables keep different concepts separately. A primary key identifies a row; a foreign key connects it to an existing row. Ownership connects one parcel to many holders. PostGIS adds real map shapes and distance functions. The exact parcel shape remains unknown; its reference point and enclosing rectangle are separate labelled fields.

## 5. The ontology is the relationship rulebook

Open ontology/README.md and ontology_diagram.png. Parcel, Owner, Village, and ClimateObservation are kinds of things. owned_by and located_in describe possible connections. This defines meanings before adding particular facts.

## 6. The graph is the connected fact collection

Open scripts/build_graph.py and ontology/knowledge_graph.json. The script reads actual database rows and writes nodes and edges. The graph has source links and approximate-distance context. The PNG shows selected relationships; the JSON and Turtle files contain the full exported graph.

## 7. Queries ask the cupboard questions

Open sql/queries.sql and scripts/answer_questions.py. SELECT means choose these fields; FROM names the table; JOIN follows a connection; WHERE selects the parcel. Answers are retrieved from the database, then formatted into outputs/answers.md and answers.json. They are not hand-entered into the README.

## 8. One command repeats the work

scripts/run_pipeline.py checks source fingerprints, normalizes, loads the selected backend, builds the graph, and asks all six questions. A repeated run replaces the project's generated snapshot without duplicating people or observations. It leaves original source files intact.

## 9. Checks catch meaningful mistakes

tests/test_pipeline.py tests missing-versus-zero, conversions, preserved IDs, historical/current distinctions, source fingerprints, shares, unknown geometry, provenance, graph connections, and native spatial distances. scripts/run_checks.py writes a readable log and a JSON result.

## 10. Demonstration files show the results

scripts/render_submission.py makes diagrams and local HTML reports from generated answers. scripts/make_screenshots.py captures those pages with a separate headless browser profile. These reports explain the actual run; they are not a deployed application or an AI agent.

## Useful Python words

| Word | Easy meaning |
| --- | --- |
| import | Bring in an existing tool |
| def | Name a reusable set of instructions |
| if | Make a choice |
| for | Repeat a step |
| try / except | Try something and handle a failure |
| return | Hand a result back |
| None / null | Unknown or missing, not zero |
| # | A comment for people; Python does not execute it |

Start with one source file and its receipt. Then follow one field, such as area, through processed CSV -> provenance -> database query -> generated answer.
""")
    write("ontology/README.md","""
# Ontology and graph meanings

An ontology defines what kinds of things exist and what relationships mean. The knowledge graph fills those definitions with the actual database records.

| Relationship | Meaning in this project |
| --- | --- |
| Parcel owned_by Owner | Current holder entry in the source; ownership edge properties include the recorded fraction and area share. |
| located_in | Administrative containment: Parcel -> Village -> Tehsil -> District -> State. |
| Parcel near Infrastructure | Source mapped feature <= 5000 m from an estimated official-envelope midpoint, within captured coverage. Straight-line projected distance; not exact boundary or road travel. |
| Parcel has_climate_observation ClimateObservation | An observation requested at the assignment village reference coordinate, linked for this study. |
| ClimateObservation sampled_at Location | Actual coordinate used in the NASA request. |
| Parcel reference_location Location | Estimated point calculated from the official plot bounds. |
| Parcel observed_in SatelliteImage | Reference browse image covering that estimated point; not proof of exact scalar parcel NDVI. |
| derived_from Source | The evidence used for an entity or assertion. |

Infrastructure subclasses are Road, RailwayLine, RailwayStation, Canal, and Waterway. AdministrativeArea subclasses are Village, Tehsil, District, and State. Khasra is stored as a scalar label scoped by village; introducing a separate Khasra class is unnecessary for this small dataset.

The design permits several owners for a parcel and several observations on different dates. Person names alone are not identities. Exact polygon and scalar NDVI absence is represented as missing data, not a false value.

ontology.ttl is an OWL/RDFS definition. knowledge_graph.ttl is the populated RDF export. Assertions are reified so source and context remain attached to relationships. knowledge_graph.json is the same project's node/edge representation, and PostgreSQL graph_nodes/graph_edges retain queryable relational copies.

ontology_diagram.png/.svg show allowed types and relations. outputs/graph_overview.png/.svg show selected actual entities; holder row labels map to the generated answer table. Full source nodes and all included nearby mapped features are in the complete exports.

The local example.org namespace is an identifier convention for this project, not a claim of a hosted service.
""")
    write("docs/DEMO.md","""
# Demonstration evidence

These are actual browser screenshots of local HTML reports generated from the executed database/query outputs. They do not claim to be screenshots of government/NASA interfaces.

1. [Pipeline and native database](../outputs/screenshots/01_pipeline.png): source integrity, counts, executed stages, native PostGIS version, and limits.
2. [Questions 1-3](../outputs/screenshots/02_land_queries.png): recorded holders/shares, normalized area, and official administrative hierarchy.
3. [Questions 4-6](../outputs/screenshots/03_map_climate_graph_queries.png): approximate infrastructure distances, NASA series, and actual relationship graph.

Local pages: outputs/demo_pipeline.html, demo_land.html, and demo_observations.html. Regenerate with scripts/render_submission.py; capture with scripts/make_screenshots.py on Windows with Edge. Use any browser's screenshot facility elsewhere.

## Optional 3-5 minute presentation

- 0:00-0:40: show README and unchanged raw data/receipts. Explain the selected parcel and two known source limits.
- 0:40-1:20: run the one-command pipeline; show successful steps and normalized CSV/provenance.
- 1:20-2:10: open the first answer page; explain current holders, shares, area, and codes.
- 2:10-3:00: show nearby infrastructure, clearly explaining the estimated reference point; show climate units and daily records.
- 3:00-3:40: compare the ontology definition with the populated graph and source links.
- 3:40-4:20: run checks or show validation.log, then explain exact polygon and numeric NDVI remain unknown.

The submitted screenshots already satisfy the brief's screenshot-or-screen-recording option. No recording is claimed to have been made.
""")
    write("data/manual/FILE_GUIDE.md","""
# Checked manual transcription

ownership_shares.csv contains 16 numbered rows copied from the fraction and area-share columns on page 1 of the saved original Bhulekh PDF. It is a project-created transcription, not an API response.

| Column | Easy meaning |
| --- | --- |
| source_order | The numbered current-holder position in the PDF and readable record |
| numerator | Top number of the recorded share fraction |
| denominator | Bottom number of the recorded share fraction |
| area_ha | Recorded area attributed to that holder, in hectares |

The source is data/raw/bhulekh/mataur_118661_khasra_798_khatauni_2026-12-11.pdf, page 1. The sources table links this transcription to that parent PDF. The script checks that all 16 positions exist, fractions total one, each area matches its fraction, and area shares total the parcel's recorded area. It does not infer current holders from historical orders.
""")

    explanations={
        "source_id":"Link to the evidence receipt in sources.","raw_path":"Original evidence file inside the project.","sha256":"Fingerprint of that evidence file.","source_url":"Original request address, if available.","accessed_at":"Recorded retrieval time; null if the supplied/manual source has no separate retrieval timestamp.","source_name":"Name of the data provider or disclosed transcription.","status":"Whether this is usable, rejected, provided, or manually transcribed evidence.","method":"How it was collected.","parent_source_id":"Earlier evidence from which this source was transcribed.",
        "name":"Canonical display name.","name_original":"Original source name, if present.","official_code":"Official identifier preserved as text, including leading zeros.","latitude":"North/south coordinate in WGS84 degrees.","longitude":"East/west coordinate in WGS84 degrees.","basis":"How the coordinate was obtained.","quality":"Recorded quality or approximation label.","source_crs":"Rule used to interpret the original map numbers.",
        "khasra_no":"Plot label scoped by village.","khata_no":"Land-record account identifier; preserve zeros.","gata_unique_code":"Longer official plot identifier from the record.","area_recorded":"Numeric area stated by the source.","area_unit":"Standard name for the recorded unit.","area_ha":"Recorded area expressed in hectares.","area_m2":"Recorded area expressed in square metres.","geometry_json":"Exact polygon GeoJSON when available; currently null.","geometry_status":"Why the exact parcel polygon is unavailable.","reference_location_id":"Link to the labelled estimated reference point.","source_envelope_json":"The source's enclosing rectangle, not the exact parcel polygon.",
        "owner_name":"Cleaned recorded holder label; source annotations remain visible.","owner_name_original":"The source name before normalization.","owner_name_latin":"Latin spelling if verified; currently unknown rather than guessed.","owner_name_script":"Writing system, here Devanagari.","owner_type":"Source record entry category, not an adjudication of legal title.","guardian_text":"Related guardian/parent/spouse wording as recorded.","residence_text":"Recorded residence wording.","source_order":"Holder's numbered source position.","share_numerator":"Top number of the ownership fraction.","share_denominator":"Bottom number of the ownership fraction.","share_area_ha":"Recorded holder area share in hectares.",
        "osm_type":"OpenStreetMap node or way.","osm_id":"Original OSM object identifier.","asset_type":"Road, railway line/station, canal, or other waterway.","canonical_ref":"Formatted route/reference such as NH-334.","aliases_json":"Alternative source names and old references, stored as a JSON list.","distance_m":"Straight-line metres from an estimated official-envelope midpoint to mapped geometry.","distance_basis":"The explicit approximation and method for that distance.","tags_json":"Original OSM labels preserved as JSON.",
        "observation_date":"Source daily/product date in ISO year-month-day format.","temp_c":"Temperature in Celsius; null is missing.","precip_mm":"Rainfall amount for the daily interval in millimetres; zero is valid.","solar_kwh_m2":"Solar energy in kWh per square metre for the daily interval.","time_standard":"NASA's reported time convention, LST.","scope":"What the observation/reference does and does not represent.","layer":"NASA's advertised image product identifier.","image_path":"Saved browse picture.","coverage_json":"Geographic window requested for the browse picture.","ndvi":"Exact scalar parcel NDVI if acquired; currently null.","land_cover":"Verified land-cover class if acquired; currently null.",
        "entity_type":"Which canonical table the field belongs to.","entity_id":"Which record the field belongs to.","field_name":"Which fact was normalized.","original_value":"Value read from the source, encoded as JSON text.","normalized_value":"Value stored after the stated rule, encoded as JSON text.","rule":"Explanation of the transformation or retained unknown.","locator":"Where to check the source, such as a holder row or JSON date key.","node_type":"Ontology class of the graph node.","label":"Human-readable graph node name.","properties_json":"The node/edge's properties stored as labelled JSON.","source_node":"Starting graph node.","target_node":"Ending graph node.","relation":"Meaning of the connection, such as owned_by.",
    }
    dictionary=["# Data dictionary in easy language","","Each CSV is one table; its first line names the columns. Canonical JSON contains the same tables as lists. Empty CSV cells become SQL NULL where the model permits missing information. Original values stay in provenance and raw evidence.",""]
    for table,columns in SCHEMA.items():
        dictionary += [f"## {table}","","| Field | Easy meaning |","| --- | --- |"]
        for part in re.split(r",\s*(?![^()]*\))",columns):
            key=part.strip().split()[0]
            if key.startswith("UNIQUE"):continue
            explanation=explanations.get(key)
            if table=="sources" and key=="source_id":explanation="Unique internal label for this evidence receipt. Other tables link to it."
            if explanation is None:
                explanation=("Link to the related "+key[:-3].replace("_"," ")+" record.") if key.endswith("_id") else "Internal value for this concept."
                if key==next(iter(load_json(ROOT/"data/processed/canonical_data.json").get(table,[{}])[0]),None):explanation="This table's internal record identifier; not necessarily an official code."
            dictionary.append(f"| `{key}` | {explanation} |")
        dictionary.append("")
    write("docs/DATA_DICTIONARY.md","\n".join(dictionary))
    processed=["# Easy notes for cleaned files","","These files are GENERATED from original evidence. Re-running normalize.py recreates them. Do not add comment rows to CSV/JSON; use these notes and the data dictionary instead.","","| File | What it contains |","| --- | --- |"]
    table_meanings={"sources":"Evidence receipts and links to original files","states":"State record","districts":"District record linked to state","tehsils":"Tehsil record linked to district","villages":"Village record with Hindi and canonical names","locations":"Estimated parcel point and separate NASA request point","parcels":"Selected plot, recorded/normalized area, and explicit unknown exact polygon","owners":"Current holder entries, original names, and script information","ownership":"Links between parcel and holders, with source fractions","infrastructure":"Mapped features, source geometry, aliases, and approximate distances","climate_observations":"Daily NASA values with units normalized","satellite_images":"Dated browse image references, with unavailable metrics left null","provenance":"Original/cleaned field pairs, source, location, and rule"}
    for table,meaning in table_meanings.items():processed.append(f"| [{table}.csv]({table}.csv) | {meaning}; {counts[table]} rows. |")
    processed += ["| [canonical_data.json](canonical_data.json) | All canonical tables as labelled lists; the loader reads this. |","| [infrastructure.geojson](infrastructure.geojson) | The mapped geometry plus properties of each cleaned infrastructure feature. |","","Read [the field-by-field dictionary](../../docs/DATA_DICTIONARY.md). A bounding rectangle is labelled separately from the exact polygon. JSON-valued fields such as aliases_json contain lists encoded as text in CSV/SQL for portability."]
    write("data/processed/FILE_GUIDE.md","\n".join(processed))
    write("sql/FILE_GUIDE.md","""
# SQL files explained

- schema.sql: creates the separate concept tables, keys, constraints, native PostGIS geometry columns, and spatial indexes.
- sqlite_schema.sql: creates the portable fallback tables. GeoJSON is stored as text because SQLite here has no PostGIS extension.
- queries.sql: the six required database questions, plus a satellite-reference companion to question 5.

SELECT chooses fields; FROM names a table; JOIN follows a link; WHERE selects the parcel. Question-mark values are bound separately by Python, not pasted into SQL. source_id links every canonical record to evidence. Exact parcel geom stays NULL.
""")
    root_guide=ROOT/"FILE_GUIDE.md"
    guide=root_guide.read_text(encoding="utf-8")
    guide=guide.split("\n## Completed pipeline: new files",1)[0]
    guide=guide.replace("| requirements.txt | Future extra Python packages go here. Current acquisition scripts use built-in tools, so only explanatory comments are present. |", "| requirements.txt | Tested versions of extra tools for coordinates, geometry, PostgreSQL, RDF, and diagrams. Acquisition-only scripts still use built-in tools. |")
    guide=guide.replace("The data/processed, sql, and ontology folders are waiting for the cleaning, database, and relationship-definition stages.","The completed processed tables, database schema, ontology, and graph are explained in docs/LEARNING_GUIDE.md and docs/DATA_DICTIONARY.md.")
    guide="\n".join([guide.strip(),"","## Completed pipeline: new files","","See [the learning walkthrough](docs/LEARNING_GUIDE.md) for the full finished flow and [the data dictionary](docs/DATA_DICTIONARY.md) for every cleaned column.","", "| File | Easy job |","| --- | --- |",
        "| scripts/project.py | Shared file, text, JSON, and identifier helpers. |","| scripts/normalize.py | Read evidence and make clean separate tables with field receipts. |","| scripts/database.py | Create/load PostGIS or the explicit SQLite fallback. |","| scripts/setup_database.py | Create local secret settings and start only the project database. |","| scripts/build_graph.py | Read the database and make real nodes/edges plus ontology exports. |","| scripts/answer_questions.py | Run the saved SQL questions and format returned answers. |","| scripts/run_pipeline.py | Repeat the whole saved-data-to-answers flow in one command. |","| scripts/run_checks.py | Run meaningful checks and save their results. |","| scripts/render_submission.py | Draw ontology/graph diagrams and generate local demo reports. |","| scripts/make_screenshots.py | Capture the generated local demo reports with isolated headless Edge. |","| scripts/export_database.py | Export SQL and optionally verify it restores into a fresh empty database. |","| scripts/finish_documentation.py | Refresh the README, learning notes, and field dictionary from completed outputs. |","| tests/test_pipeline.py | Check conversions, unknowns, source integrity, relationships, and native distances. |","| compose.yaml | Describe the isolated local PostgreSQL/PostGIS service and volume. |","| .env.example | Safe example database settings; real random password is in ignored .env. |","| data/reference/challenge.pdf | Unchanged supplied assignment brief. |","| data/manual/ownership_shares.csv | Disclosed transcription of recorded share fractions/areas, with companion notes. |","| outputs/answers.json / answers.md | Complete six generated answers; JSON holds full rows, Markdown is readable. |","| outputs/run_report*.json | Backend, source-integrity result, counts, graph size, run time, canonical fingerprint. |","| outputs/database_*.json | Executed database backend/version and loaded row counts; dump-validation file records a restore check. |","| outputs/validation.json / validation.log | Current primary-backend test summary and detailed log. |","| outputs/reproducibility.json | Repeated-run and cross-backend comparison evidence. |","| outputs/demo_*.html | Offline report pages generated from query outputs. |","| outputs/screenshots/*.png | Actual headless-browser screenshots of those local pages. |","| outputs/screenshot_manifest.json | Which local page produced each screenshot. |","| outputs/graph_overview.png / .svg | Selected actual relationships; complete graph is in ontology JSON/Turtle. |","| outputs/heuro_postgis_dump.sql | Portable SQL export of the dedicated project database, without ownership/privileges or password. |","| ontology/ontology.ttl | Allowed classes and relationship definitions. |","| ontology/knowledge_graph.json / .ttl | Full populated graph from the database. |","| ontology/ontology_diagram.png / .svg | Picture of allowed types and relationships. |","", "Generated JSON remains valid without inserted comments. Existing raw-folder guides explain each original response and receipt. Cleaned-table labels are explained in data/processed/FILE_GUIDE.md. User secrets, caches, and virtual environments are local-only.",""])
    write("FILE_GUIDE.md",guide)
    write("requirements.txt","""
# Tested versions: these add mapping, PostgreSQL, graph, and diagram tools.
# Install with the project's virtual environment, not the system Python.
pyproj==3.8.0
shapely==2.2.0
psycopg[binary]==3.3.10
rdflib==7.6.0
matplotlib==3.11.2
""")
    ignore=ROOT/".gitignore";current=ignore.read_text(encoding="utf-8")
    for pattern in [".browser-cache/","outputs/*.sqlite","outputs/*.sqlite-*"]:
        if pattern not in current.splitlines():current+="\n"+pattern+"\n"
    write(".gitignore",current)
    print("Finished README, learning notes, dictionary, ontology notes, and data-file guides.")


if __name__=="__main__":main()
