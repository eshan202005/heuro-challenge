# Easy notes for cleaned files

These files are GENERATED from original evidence. Re-running normalize.py recreates them. Do not add comment rows to CSV/JSON; use these notes and the data dictionary instead.

| File | What it contains |
| --- | --- |
| [sources.csv](sources.csv) | Evidence receipts and links to original files; 22 rows. |
| [states.csv](states.csv) | State record; 1 rows. |
| [districts.csv](districts.csv) | District record linked to state; 1 rows. |
| [tehsils.csv](tehsils.csv) | Tehsil record linked to district; 1 rows. |
| [villages.csv](villages.csv) | Village record with Hindi and canonical names; 1 rows. |
| [locations.csv](locations.csv) | Estimated parcel point and separate NASA request point; 2 rows. |
| [parcels.csv](parcels.csv) | Selected plot, recorded/normalized area, and explicit unknown exact polygon; 1 rows. |
| [owners.csv](owners.csv) | Current holder entries, original names, and script information; 16 rows. |
| [ownership.csv](ownership.csv) | Links between parcel and holders, with source fractions; 16 rows. |
| [infrastructure.csv](infrastructure.csv) | Mapped features, source geometry, aliases, and approximate distances; 340 rows. |
| [climate_observations.csv](climate_observations.csv) | Daily NASA values with units normalized; 31 rows. |
| [satellite_images.csv](satellite_images.csv) | Dated browse image references, with unavailable metrics left null; 3 rows. |
| [provenance.csv](provenance.csv) | Original/cleaned field pairs, source, location, and rule; 5008 rows. |
| [canonical_data.json](canonical_data.json) | All canonical tables as labelled lists; the loader reads this. |
| [infrastructure.geojson](infrastructure.geojson) | The mapped geometry plus properties of each cleaned infrastructure feature. |

Read [the field-by-field dictionary](../../docs/DATA_DICTIONARY.md). A bounding rectangle is labelled separately from the exact polygon. JSON-valued fields such as aliases_json contain lists encoded as text in CSV/SQL for portability.
