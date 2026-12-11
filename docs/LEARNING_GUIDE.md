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
