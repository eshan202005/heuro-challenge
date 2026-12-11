# First acquisition stage: Mataur Khasra 798

> Easy explanation: This is our collection notebook: what we tried, what worked, and what failed. Earlier entries describe earlier attempts; later entries can resolve an earlier failure. See [the file guide](../FILE_GUIDE.md) for JSON report fields.

Logged at: 2026-12-11T15:51:20.071160+00:00

## Scope and result

Selected Khasra 798 in Mataur village (118661) as the primary study parcel. This stage collected land-record evidence and administrative verification. It does not complete all assignment data acquisition, normalization, database construction, or the six generated answers.

## Original evidence saved

- Khatauni PDF: [`data/raw/bhulekh/mataur_118661_khasra_798_khatauni_2026-12-11.pdf`](../data/raw/bhulekh/mataur_118661_khasra_798_khatauni_2026-12-11.pdf). Downloaded through the official UP Bhulekh public interface; original downloaded bytes preserved.
- Village-verification HTML: [`data/raw/geodashboard/sardhana_00732_20261211T154923869875Z.html`](../data/raw/geodashboard/sardhana_00732_20261211T154923869875Z.html). Downloaded from the exact GeoDashboard endpoint supplied in the assignment.
- Each source file has a neighboring `.metadata.json` file with its source URL, acquisition time, and SHA-256 fingerprint. Metadata files are project-created records, not original source responses.

## Bhulekh acquisition steps

1. Open `https://upbhulekh.gov.in/`.
2. Open Bhulekh services and choose the public Khatauni extract service.
3. Choose Meerut, Sardhana, and Mataur (118661).
4. Keep the current Khatauni option.
5. Enter 798 using the portal's on-screen numeric keypad; the text field itself is disabled for typing.
6. Search, select the returned result, and open the detailed extract.
7. Use Download PDF. The download was named `Udran_Khatoni.pdf`; its unchanged bytes were copied to the descriptive project filename above.

The portal's detailed route is session-dependent: `https://upbhulekh.gov.in/#/udran_khatauni`. The route alone may not reopen the same record; follow the selection steps.

## Source observations for later extraction

These observations describe the evidence and are not substitutes for the required database-generated answers.

- District shown: Meerut; tehsil: Sardhana; village: Mataur (118661).
- Khasra: 798; current Khata: 00155; Gata unique code: 1186610798000012.
- Recorded total parcel area shown: `0.025000` hectares.
- The current-holder table contains 16 numbered entries with corresponding fractional shares and area shares. Future ownership records must support multiple holders and preserve their source order.
- Historical mutation and previous-order sections are separate from the current-holder table. Former names and historical Khata references must not automatically become current owners or current identifiers.
- The PDF labels itself an uncertified informational extract. This project records what the source says; it does not adjudicate legal title.
- The PDF has four image-based pages. All four were rendered and inspected; ordinary text extraction returned no text on page one. Later extraction must use a documented, checked method instead of assuming a text parser can read it.

## GeoDashboard verification

The saved report's complete matching row identifies `Meerut`, `Sardhana`, `मटौर`, and village code `118661`. Its Village Khatauni, linked-village, and georeference-village fields are displayed as `1`. Those report flags do not prove that a particular parcel polygon can be downloaded.

Repeat the download from the project root:

```powershell
python scripts/collect_geodashboard.py
```

The script uses only Python's standard library, saves the received bytes unchanged, creates timestamped captures, and records failures instead of inventing a successful response. No extra packages were installed.

## BhuNaksha attempt and unresolved geometry

Visited `https://upbhunaksha.gov.in/`, selected district 138, tehsil 00732, and village 118661, then searched plot 798.

The Plot Details panel displayed Khata 00155, plot 798, recorded area 0.025000 hectares, and 16 holder entries. Opening Map Report navigated to:

`https://upbhunaksha.gov.in/plotreport/13800732118661/undefined`

The report displayed `Failed to load plot image.` and disabled Print and Plot Report PDF. Changing Dynamic scale to Fixed Scale (1:1000) produced the same failure. After navigating back, a `no plot found` notification appeared and location selectors reset, while the banner briefly retained the prior selection. That inconsistent screen was not accepted as parcel geometry evidence.

No valid parcel map report, coordinate polygon, or adjoining-plot list was acquired. The project leaves geometry unknown. No plot shape, centroid, or infrastructure distance was invented. A later retry or an official extract may resolve this gap.

## Still pending

- Reliable parcel geometry and adjoining identifiers.
- NASA POWER climate capture.
- OpenStreetMap infrastructure capture.
- Satellite product or imagery reference.
- Normalization, canonical tables, ontology, populated graph, and query-generated answers.


## Second collection pass: all remaining source categories

The earlier pending list is historical. This pass collected the remaining required source categories and resolved the public parcel-map report failure. Exact vector geometry and scalar parcel NDVI remain unavailable as explained below.

### NASA POWER climate

Used the exact API URL supplied in the assignment, requesting 2026-10-01 through 2026-10-31 at latitude 29.1378 and longitude 77.7162. The original JSON contains 31 nonmissing daily values for each of T2M, PRECTOTCORR, and ALLSKY_SFC_SW_DWN. The response reports Celsius, mm/day, and MJ/m2/day, respectively. Solar values have not been converted in the raw file. Fill value is -999.0; time standard is LST. These are gridded estimates requested at the village-reference coordinate.

### OpenStreetMap infrastructure

Used the documented, read-only OSM map export API with bbox west=77.6762, south=29.0978, east=77.7562, north=29.1778. Saved the original XML, including node coordinates, way-node references, relation members, source versions, and tags. Validation found 11,678 nodes, 447 ways, and 14 relations. The capture includes Daurala station / DRLA, NH334 with ref:old=NH58 on relevant segments, rail lines, and canal features. These features have not been cleaned, merged, or assigned parcel distances. Attribution: OpenStreetMap contributors; license: ODbL, https://www.openstreetmap.org/copyright.

### NASA GIBS satellite references

Saved WMS and WMTS capabilities first to discover real layer identifiers, dates, and metadata references. Requested EPSG:4326 WMS 1.1.1 PNGs for a village-centred window (77.6662,29.0878,77.7662,29.1878), with explicit dates and 512-by-512 output dimensions. Saved MODIS Terra true-colour imagery for October 1 and 15, and rolling eight-day NDVI browse imagery requested for October 15, 2026. Also saved the original NDVI legend and version-1.3 colour-map XML. The advertised tile-matrix set for these layers is 250m; resizing to 512 pixels does not create finer sensor measurements. No exact scalar parcel NDVI is inferred.

The per-layer MetadataURL links advertised by WMS returned HTTP 200 HTML directory listings, not product metadata XML. Both original responses remain saved and are marked rejected content in the inventory. The WMTS catalogue and advertised colour-map URL supplied usable references. GIBS was selected from the assignment's AppEEARS/GIBS alternatives; AppEEARS account creation and optional Bhuvan were not required for this path.

### BhuNaksha public-service retry

Downloaded the official homepage and the public main JavaScript file it references, solely to identify the read-only service methods used by its map interface. No application login, token access, or protected write operation was attempted.

The previous browser-generated report route had plotNo=undefined. The public client defines a report request to `/bhunakshaserver/api/plots` with gisCode, plotNo, and scale type. A request with gisCode=13800732118661, plotNo=798, type=D succeeded and returned an imageBase64 field and scale 1:1785. The original JSON is preserved. Its image field was decoded unchanged into outputs/previews/parcel_798_official_map.png; parent-response metadata is saved beside the preview.

The public `MapInfo/getPlotByPlotNo` request returned the plot ID and bounding rectangle. `MapInfo/getPlotInfo` returned readable recorded-holder details. `MapInfo/getVVVVExtentGeoref` returned the official map reference EPSG:32644. The map preview shows the highlighted 798 plot and nearby parcel labels; adjacency has not been inferred from labels alone.

The separate exact-vector request to `v1/khasramap/plot` returned HTTP 401 with `Missing or invalid Authorization header`. Its original response is preserved. This authorization requirement was respected: no token was invented, obtained from private state, or bypassed. Exact polygon geometry remains null; source bounds are preserved with their CRS.

### Verification and repeatability

All 20 original response files match their saved SHA-256 fingerprints. Seventeen are usable responses; one is an authorization rejection and two contain rejected metadata content. The inventory distinguishes transport success, usable content, and scientific limitations. Original error bodies have not been deleted or mistaken for acquired data.

Run the scripts listed in the README to obtain new timestamped source captures. Run `python scripts/verify_raw_sources.py` to regenerate the evidence inventory without network requests. The five scripts use only Python's standard library. The raw source files have not been normalized or edited.
