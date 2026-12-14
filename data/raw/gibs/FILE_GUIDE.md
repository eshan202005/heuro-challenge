# Easy file notes: gibs

GIBS is NASA's satellite-image service. Pictures show the area; legends explain colours; catalogues list available pictures. These are browse images, not exact measurements of our small parcel.

JSON stores labelled information. A `.metadata.json` file is our download receipt. It is different from the actual source data.

These notes are beside the files because JSON has no comment syntax, and the original source bytes must stay unchanged.

Long filename numbers record the download time; Z means UTC. They keep different captures separate.

## MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-01_20261211T160037255706Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-01_20261211T160037255706Z.metadata.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `metadata_kind` | Explains that this receipt was made by our project. |
| `source` | The website or service that supplied this information. |
| `source_url` | The exact internet address used for the request. |
| `requested_at_utc` | When we sent the request, using UTC time. |
| `context` | Our request choices and scope: for example date, image layer, or map rectangle. |
| `request_method` | GET requests a URL; POST can send search fields in a request body. |
| `status` | Whether the download request succeeded or failed. Content still needs checking. |
| `http_status` | The website's response code. 200 usually means the request was served; 401 means authorization is needed. |
| `content_type` | What kind of content the server said it sent, such as JSON, HTML, or PNG. |
| `final_url` | The address that actually served the response, after any redirects. |
| `response_date` | The date/time reported in the server's response headers. |
| `retrieved_at_utc` | When the reply was received, using UTC time. |
| `file` | The saved file's address inside this project. |
| `bytes` | The size of the saved reply. |
| `sha256` | A fingerprint used to check whether the file bytes changed; it does not prove the source is true. |


## MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-01_20261211T160037255706Z.png

A NASA satellite browse picture around the village, requested for October 1, 2026. True colour aims to resemble ordinary visible colours. It is not a close-up survey of this small plot.

[Open this file](MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-01_20261211T160037255706Z.png)

## MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-15_20261211T155716371311Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-15_20261211T155716371311Z.metadata.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `metadata_kind` | Explains that this receipt was made by our project. |
| `source` | The website or service that supplied this information. |
| `source_url` | The exact internet address used for the request. |
| `requested_at_utc` | When we sent the request, using UTC time. |
| `context` | Our request choices and scope: for example date, image layer, or map rectangle. |
| `request_method` | GET requests a URL; POST can send search fields in a request body. |
| `status` | Whether the download request succeeded or failed. Content still needs checking. |
| `http_status` | The website's response code. 200 usually means the request was served; 401 means authorization is needed. |
| `content_type` | What kind of content the server said it sent, such as JSON, HTML, or PNG. |
| `final_url` | The address that actually served the response, after any redirects. |
| `response_date` | The date/time reported in the server's response headers. |
| `retrieved_at_utc` | When the reply was received, using UTC time. |
| `file` | The saved file's address inside this project. |
| `bytes` | The size of the saved reply. |
| `sha256` | A fingerprint used to check whether the file bytes changed; it does not prove the source is true. |


## MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-15_20261211T155716371311Z.png

A NASA satellite browse picture around the village, requested for October 15, 2026. True colour aims to resemble ordinary visible colours. It is not a close-up survey of this small plot.

[Open this file](MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-15_20261211T155716371311Z.png)

## MODIS_Terra_CorrectedReflectance_TrueColor_product_metadata_20261211T155716371311Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](MODIS_Terra_CorrectedReflectance_TrueColor_product_metadata_20261211T155716371311Z.metadata.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `metadata_kind` | Explains that this receipt was made by our project. |
| `source` | The website or service that supplied this information. |
| `source_url` | The exact internet address used for the request. |
| `requested_at_utc` | When we sent the request, using UTC time. |
| `context` | Our request choices and scope: for example date, image layer, or map rectangle. |
| `request_method` | GET requests a URL; POST can send search fields in a request body. |
| `status` | Whether the download request succeeded or failed. Content still needs checking. |
| `http_status` | The website's response code. 200 usually means the request was served; 401 means authorization is needed. |
| `content_type` | What kind of content the server said it sent, such as JSON, HTML, or PNG. |
| `final_url` | The address that actually served the response, after any redirects. |
| `response_date` | The date/time reported in the server's response headers. |
| `retrieved_at_utc` | When the reply was received, using UTC time. |
| `file` | The saved file's address inside this project. |
| `bytes` | The size of the saved reply. |
| `sha256` | A fingerprint used to check whether the file bytes changed; it does not prove the source is true. |


## MODIS_Terra_CorrectedReflectance_TrueColor_product_metadata_20261211T155716371311Z.html

We requested a product description, but the website returned an HTML directory listing. Kept as rejected-content evidence; it is not usable XML product metadata.

[Open this file](MODIS_Terra_CorrectedReflectance_TrueColor_product_metadata_20261211T155716371311Z.html)

## MODIS_Terra_NDVI_8Day_2026-10-15_20261211T155716371311Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](MODIS_Terra_NDVI_8Day_2026-10-15_20261211T155716371311Z.metadata.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `metadata_kind` | Explains that this receipt was made by our project. |
| `source` | The website or service that supplied this information. |
| `source_url` | The exact internet address used for the request. |
| `requested_at_utc` | When we sent the request, using UTC time. |
| `context` | Our request choices and scope: for example date, image layer, or map rectangle. |
| `request_method` | GET requests a URL; POST can send search fields in a request body. |
| `status` | Whether the download request succeeded or failed. Content still needs checking. |
| `http_status` | The website's response code. 200 usually means the request was served; 401 means authorization is needed. |
| `content_type` | What kind of content the server said it sent, such as JSON, HTML, or PNG. |
| `final_url` | The address that actually served the response, after any redirects. |
| `response_date` | The date/time reported in the server's response headers. |
| `retrieved_at_utc` | When the reply was received, using UTC time. |
| `file` | The saved file's address inside this project. |
| `bytes` | The size of the saved reply. |
| `sha256` | A fingerprint used to check whether the file bytes changed; it does not prove the source is true. |


## MODIS_Terra_NDVI_8Day_2026-10-15_20261211T155716371311Z.png

A coloured vegetation-index browse image requested for October 15, 2026, using a rolling eight-day product. It is not an exact numeric parcel NDVI.

[Open this file](MODIS_Terra_NDVI_8Day_2026-10-15_20261211T155716371311Z.png)

## MODIS_Terra_NDVI_8Day_legend_20261211T155716371311Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](MODIS_Terra_NDVI_8Day_legend_20261211T155716371311Z.metadata.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `metadata_kind` | Explains that this receipt was made by our project. |
| `source` | The website or service that supplied this information. |
| `source_url` | The exact internet address used for the request. |
| `requested_at_utc` | When we sent the request, using UTC time. |
| `context` | Our request choices and scope: for example date, image layer, or map rectangle. |
| `request_method` | GET requests a URL; POST can send search fields in a request body. |
| `status` | Whether the download request succeeded or failed. Content still needs checking. |
| `http_status` | The website's response code. 200 usually means the request was served; 401 means authorization is needed. |
| `content_type` | What kind of content the server said it sent, such as JSON, HTML, or PNG. |
| `final_url` | The address that actually served the response, after any redirects. |
| `response_date` | The date/time reported in the server's response headers. |
| `retrieved_at_utc` | When the reply was received, using UTC time. |
| `file` | The saved file's address inside this project. |
| `bytes` | The size of the saved reply. |
| `sha256` | A fingerprint used to check whether the file bytes changed; it does not prove the source is true. |


## MODIS_Terra_NDVI_8Day_legend_20261211T155716371311Z.png

A small colour-key picture showing how to read the vegetation-index image.

[Open this file](MODIS_Terra_NDVI_8Day_legend_20261211T155716371311Z.png)

## MODIS_Terra_NDVI_8Day_product_metadata_20261211T155716371311Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](MODIS_Terra_NDVI_8Day_product_metadata_20261211T155716371311Z.metadata.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `metadata_kind` | Explains that this receipt was made by our project. |
| `source` | The website or service that supplied this information. |
| `source_url` | The exact internet address used for the request. |
| `requested_at_utc` | When we sent the request, using UTC time. |
| `context` | Our request choices and scope: for example date, image layer, or map rectangle. |
| `request_method` | GET requests a URL; POST can send search fields in a request body. |
| `status` | Whether the download request succeeded or failed. Content still needs checking. |
| `http_status` | The website's response code. 200 usually means the request was served; 401 means authorization is needed. |
| `content_type` | What kind of content the server said it sent, such as JSON, HTML, or PNG. |
| `final_url` | The address that actually served the response, after any redirects. |
| `response_date` | The date/time reported in the server's response headers. |
| `retrieved_at_utc` | When the reply was received, using UTC time. |
| `file` | The saved file's address inside this project. |
| `bytes` | The size of the saved reply. |
| `sha256` | A fingerprint used to check whether the file bytes changed; it does not prove the source is true. |


## MODIS_Terra_NDVI_8Day_product_metadata_20261211T155716371311Z.html

We requested a product description, but the website returned an HTML directory listing. Kept as rejected-content evidence; it is not usable XML product metadata.

[Open this file](MODIS_Terra_NDVI_8Day_product_metadata_20261211T155716371311Z.html)

## NDVI_colormap_v1_3_20261211T160037255706Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](NDVI_colormap_v1_3_20261211T160037255706Z.metadata.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `metadata_kind` | Explains that this receipt was made by our project. |
| `source` | The website or service that supplied this information. |
| `source_url` | The exact internet address used for the request. |
| `requested_at_utc` | When we sent the request, using UTC time. |
| `context` | Our request choices and scope: for example date, image layer, or map rectangle. |
| `request_method` | GET requests a URL; POST can send search fields in a request body. |
| `status` | Whether the download request succeeded or failed. Content still needs checking. |
| `http_status` | The website's response code. 200 usually means the request was served; 401 means authorization is needed. |
| `content_type` | What kind of content the server said it sent, such as JSON, HTML, or PNG. |
| `final_url` | The address that actually served the response, after any redirects. |
| `response_date` | The date/time reported in the server's response headers. |
| `retrieved_at_utc` | When the reply was received, using UTC time. |
| `file` | The saved file's address inside this project. |
| `bytes` | The size of the saved reply. |
| `sha256` | A fingerprint used to check whether the file bytes changed; it does not prove the source is true. |


## NDVI_colormap_v1_3_20261211T160037255706Z.xml

NASA's computer-readable colour key: colours, their NDVI ranges, and missing-data colours. The labels rgb and value describe a colour and the range it represents.

[Open this file](NDVI_colormap_v1_3_20261211T160037255706Z.xml)

## wms_capabilities_20261211T155447279001Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](wms_capabilities_20261211T155447279001Z.metadata.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `metadata_kind` | Explains that this receipt was made by our project. |
| `source` | The website or service that supplied this information. |
| `source_url` | The exact internet address used for the request. |
| `requested_at_utc` | When we sent the request, using UTC time. |
| `context` | Our request choices and scope: for example date, image layer, or map rectangle. |
| `status` | Whether the download request succeeded or failed. Content still needs checking. |
| `http_status` | The website's response code. 200 usually means the request was served; 401 means authorization is needed. |
| `content_type` | What kind of content the server said it sent, such as JSON, HTML, or PNG. |
| `final_url` | The address that actually served the response, after any redirects. |
| `response_date` | The date/time reported in the server's response headers. |
| `retrieved_at_utc` | When the reply was received, using UTC time. |
| `file` | The saved file's address inside this project. |
| `bytes` | The size of the saved reply. |
| `sha256` | A fingerprint used to check whether the file bytes changed; it does not prove the source is true. |


## wms_capabilities_20261211T155447279001Z.xml

NASA's image menu: layer names, available dates, formats, and options for asking for a picture of a chosen rectangle.

[Open this file](wms_capabilities_20261211T155447279001Z.xml)

Useful labels: `Layer` is an image choice, `Identifier`/`Name` is its request name, `Time` is its date choice, `Format` is the file type, and `TileMatrixSet` describes a map-tile grid.

## wmts_capabilities_20261211T155954049882Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](wmts_capabilities_20261211T155954049882Z.metadata.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `metadata_kind` | Explains that this receipt was made by our project. |
| `source` | The website or service that supplied this information. |
| `source_url` | The exact internet address used for the request. |
| `requested_at_utc` | When we sent the request, using UTC time. |
| `context` | Our request choices and scope: for example date, image layer, or map rectangle. |
| `request_method` | GET requests a URL; POST can send search fields in a request body. |
| `status` | Whether the download request succeeded or failed. Content still needs checking. |
| `http_status` | The website's response code. 200 usually means the request was served; 401 means authorization is needed. |
| `content_type` | What kind of content the server said it sent, such as JSON, HTML, or PNG. |
| `final_url` | The address that actually served the response, after any redirects. |
| `response_date` | The date/time reported in the server's response headers. |
| `retrieved_at_utc` | When the reply was received, using UTC time. |
| `file` | The saved file's address inside this project. |
| `bytes` | The size of the saved reply. |
| `sha256` | A fingerprint used to check whether the file bytes changed; it does not prove the source is true. |


## wmts_capabilities_20261211T155954049882Z.xml

NASA's tile-image menu: layer names, dates, tile resolutions, and links to legends and colour maps. Tiles are map pieces that fit together.

[Open this file](wmts_capabilities_20261211T155954049882Z.xml)

Useful labels: `Layer` is an image choice, `Identifier`/`Name` is its request name, `Time` is its date choice, `Format` is the file type, and `TileMatrixSet` describes a map-tile grid.

## Why two product-metadata files are HTML

The service returned HTML directory listings instead of product XML. We corrected their extensions to `.html` without changing the response bytes. Their receipts preserve the original saved paths and hashes. They remain rejected content. The valid catalogue files are `wms_capabilities_20261211T155447279001Z.xml`, `wmts_capabilities_20261211T155954049882Z.xml`, and `NDVI_colormap_v1_3_20261211T160037255706Z.xml`. Large catalogues may require downloading via GitHub Raw instead of inline preview.
