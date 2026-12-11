# Raw-data inventory

> Easy explanation: This is our file checklist. Each row links to a saved website response. Usable, authorization-required, and wrong-content replies are separated. A matching fingerprint checks file integrity, not whether every source claim is true. See [the file guide](../FILE_GUIDE.md) for JSON report fields.

Generated: 2026-12-11T16:02:55.851100+00:00

Original response files with matching SHA-256 fingerprints: 20.

HTTP success alone does not establish useful data: rejected content and authorization failures are listed separately.

| Group | Saved response | Bytes | Validation |
| --- | --- | ---: | --- |
| bhulekh | [mataur_118661_khasra_798_khatauni_2026-12-11.pdf](../data/raw/bhulekh/mataur_118661_khasra_798_khatauni_2026-12-11.pdf) | 2233141 | usable_response |
| bhunaksha | [mataur_map_reference_20261211T155909904955Z.json](../data/raw/bhunaksha/mataur_map_reference_20261211T155909904955Z.json) | 291 | usable_response |
| bhunaksha | [parcel_798_geometry_20261211T155909904955Z.error-body](../data/raw/bhunaksha/parcel_798_geometry_20261211T155909904955Z.error-body) | 52 | authorization_required |
| bhunaksha | [parcel_798_geometry_lookup_20261211T155740662191Z.json](../data/raw/bhunaksha/parcel_798_geometry_lookup_20261211T155740662191Z.json) | 147 | usable_response |
| bhunaksha | [parcel_798_map_report_20261211T155740662191Z.json](../data/raw/bhunaksha/parcel_798_map_report_20261211T155740662191Z.json) | 15627 | usable_response |
| bhunaksha | [parcel_798_plot_info_20261211T155740662191Z.html](../data/raw/bhunaksha/parcel_798_plot_info_20261211T155740662191Z.html) | 9487 | usable_response |
| bhunaksha | [portal_home_20261211T155514557892Z.html](../data/raw/bhunaksha/portal_home_20261211T155514557892Z.html) | 61851 | usable_response |
| bhunaksha | [public_portal_client_20261211T155609603930Z.js](../data/raw/bhunaksha/public_portal_client_20261211T155609603930Z.js) | 3231077 | usable_response |
| geodashboard | [sardhana_00732_20261211T154923869875Z.html](../data/raw/geodashboard/sardhana_00732_20261211T154923869875Z.html) | 145629 | usable_response |
| gibs | [MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-01_20261211T160037255706Z.png](../data/raw/gibs/MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-01_20261211T160037255706Z.png) | 9711 | usable_response |
| gibs | [MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-15_20261211T155716371311Z.png](../data/raw/gibs/MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-15_20261211T155716371311Z.png) | 8692 | usable_response |
| gibs | [MODIS_Terra_CorrectedReflectance_TrueColor_product_metadata_20261211T155716371311Z.xml](../data/raw/gibs/MODIS_Terra_CorrectedReflectance_TrueColor_product_metadata_20261211T155716371311Z.xml) | 951 | rejected_content |
| gibs | [MODIS_Terra_NDVI_8Day_2026-10-15_20261211T155716371311Z.png](../data/raw/gibs/MODIS_Terra_NDVI_8Day_2026-10-15_20261211T155716371311Z.png) | 9901 | usable_response |
| gibs | [MODIS_Terra_NDVI_8Day_legend_20261211T155716371311Z.png](../data/raw/gibs/MODIS_Terra_NDVI_8Day_legend_20261211T155716371311Z.png) | 3960 | usable_response |
| gibs | [MODIS_Terra_NDVI_8Day_product_metadata_20261211T155716371311Z.xml](../data/raw/gibs/MODIS_Terra_NDVI_8Day_product_metadata_20261211T155716371311Z.xml) | 951 | rejected_content |
| gibs | [NDVI_colormap_v1_3_20261211T160037255706Z.xml](../data/raw/gibs/NDVI_colormap_v1_3_20261211T160037255706Z.xml) | 27852 | usable_response |
| gibs | [wms_capabilities_20261211T155447279001Z.xml](../data/raw/gibs/wms_capabilities_20261211T155447279001Z.xml) | 2587401 | usable_response |
| gibs | [wmts_capabilities_20261211T155954049882Z.xml](../data/raw/gibs/wmts_capabilities_20261211T155954049882Z.xml) | 5950678 | usable_response |
| nasa_power | [mataur_daily_20261001_20261031_20261211T155447279001Z.json](../data/raw/nasa_power/mataur_daily_20261001_20261031_20261211T155447279001Z.json) | 2212 | usable_response |
| osm | [mataur_surroundings_20261211T155447279001Z.osm](../data/raw/osm/mataur_surroundings_20261211T155447279001Z.osm) | 2796754 | usable_response |

## Remaining gaps

- Exact vector parcel polygon: public map image, plot bounds, and EPSG:32644 reference acquired; vector endpoint returns HTTP 401.
- No exact numeric parcel NDVI, land-cover class, or satellite elevation raster acquired. GIBS browse imagery, legend, and colour-map metadata are available.
- NASA and satellite requests use assignment village-reference coordinates, not a surveyed parcel coordinate.

## Optional source choice

GIBS selected from the assignment's AppEEARS/GIBS alternatives. AppEEARS login and optional Bhuvan were not needed for the selected browse-imagery path.
