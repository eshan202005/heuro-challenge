# Easy file notes: bhunaksha

This folder holds official parcel-map responses, readable holder information, and supporting website files. The public map picture succeeded; the exact vector boundary request needed authorization.

JSON stores labelled information. A `.metadata.json` file is our download receipt. It is different from the actual source data.

These notes are beside the files because JSON has no comment syntax, and the original source bytes must stay unchanged.

Long filename numbers record the download time; Z means UTC. They keep different captures separate.

## mataur_map_reference_20261211T155909904955Z.json

The map's coordinate-system label EPSG:32644, village description, and overall map rectangle.

[Open this file](mataur_map_reference_20261211T155909904955Z.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `xmin` | Left edge of the map's overall rectangle. |
| `ymin` | Bottom edge of the map's overall rectangle. |
| `xmax` | Right edge of the map's overall rectangle. |
| `ymax` | Top edge of the map's overall rectangle. |
| `attribution` | The location label or credit supplied by the map service. |
| `scaleFactor` | A scale setting supplied by the map service. |
| `crs` | The coordinate-system label: the rule for interpreting the map's numbers. |
| `gisCode` | The service's combined administrative code for this village map. |


## mataur_map_reference_20261211T155909904955Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](mataur_map_reference_20261211T155909904955Z.metadata.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `metadata_kind` | Explains that this receipt was made by our project. |
| `source` | The website or service that supplied this information. |
| `source_url` | The exact internet address used for the request. |
| `requested_at_utc` | When we sent the request, using UTC time. |
| `context` | Our request choices and scope: for example date, image layer, or map rectangle. |
| `request_method` | GET requests a URL; POST can send search fields in a request body. |
| `request_body_utf8` | The exact text of search fields sent with a request. |
| `status` | Whether the download request succeeded or failed. Content still needs checking. |
| `http_status` | The website's response code. 200 usually means the request was served; 401 means authorization is needed. |
| `content_type` | What kind of content the server said it sent, such as JSON, HTML, or PNG. |
| `final_url` | The address that actually served the response, after any redirects. |
| `response_date` | The date/time reported in the server's response headers. |
| `retrieved_at_utc` | When the reply was received, using UTC time. |
| `file` | The saved file's address inside this project. |
| `bytes` | The size of the saved reply. |
| `sha256` | A fingerprint used to check whether the file bytes changed; it does not prove the source is true. |


## parcel_798_geometry_20261211T155909904955Z.error-body

The service's original authorization-rejection message. It explains why we do not have the exact vector boundary. This is failure evidence, not a polygon.

[Open this file](parcel_798_geometry_20261211T155909904955Z.error-body)

## parcel_798_geometry_20261211T155909904955Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](parcel_798_geometry_20261211T155909904955Z.metadata.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `metadata_kind` | Explains that this receipt was made by our project. |
| `source` | The website or service that supplied this information. |
| `source_url` | The exact internet address used for the request. |
| `requested_at_utc` | When we sent the request, using UTC time. |
| `context` | Our request choices and scope: for example date, image layer, or map rectangle. |
| `request_method` | GET requests a URL; POST can send search fields in a request body. |
| `request_body_utf8` | The exact text of search fields sent with a request. |
| `status` | Whether the download request succeeded or failed. Content still needs checking. |
| `http_status` | The website's response code. 200 usually means the request was served; 401 means authorization is needed. |
| `error` | The problem reported by a failed request. |
| `retrieved_at_utc` | When the reply was received, using UTC time. |
| `file` | The saved file's address inside this project. |
| `bytes` | The size of the saved reply. |
| `sha256` | A fingerprint used to check whether the file bytes changed; it does not prove the source is true. |


## parcel_798_geometry_lookup_20261211T155740662191Z.json

The service's internal plot ID and a rectangle enclosing plot 798. The rectangle is not the exact plot boundary.

[Open this file](parcel_798_geometry_lookup_20261211T155740662191Z.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `miny` | Bottom edge of the enclosing plot rectangle, in the source map coordinates. |
| `minx` | Left edge of the enclosing plot rectangle, in the source map coordinates. |
| `maxy` | Top edge of the enclosing plot rectangle, in the source map coordinates. |
| `maxx` | Right edge of the enclosing plot rectangle, in the source map coordinates. |
| `id` | The service's internal plot identifier. |
| `kide` | The plot label returned by the service, here 798. |


## parcel_798_geometry_lookup_20261211T155740662191Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](parcel_798_geometry_lookup_20261211T155740662191Z.metadata.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `metadata_kind` | Explains that this receipt was made by our project. |
| `source` | The website or service that supplied this information. |
| `source_url` | The exact internet address used for the request. |
| `requested_at_utc` | When we sent the request, using UTC time. |
| `context` | Our request choices and scope: for example date, image layer, or map rectangle. |
| `request_method` | GET requests a URL; POST can send search fields in a request body. |
| `request_body_utf8` | The exact text of search fields sent with a request. |
| `status` | Whether the download request succeeded or failed. Content still needs checking. |
| `http_status` | The website's response code. 200 usually means the request was served; 401 means authorization is needed. |
| `content_type` | What kind of content the server said it sent, such as JSON, HTML, or PNG. |
| `final_url` | The address that actually served the response, after any redirects. |
| `response_date` | The date/time reported in the server's response headers. |
| `retrieved_at_utc` | When the reply was received, using UTC time. |
| `file` | The saved file's address inside this project. |
| `bytes` | The size of the saved reply. |
| `sha256` | A fingerprint used to check whether the file bytes changed; it does not prove the source is true. |


## parcel_798_map_report_20261211T155740662191Z.json

The original official map picture packaged as Base64 text, plus its map scale. Our previews folder holds a viewable decoding.

[Open this file](parcel_798_map_report_20261211T155740662191Z.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `imageBase64` | The original map picture packaged as a long text string. Decode it to view the picture. |
| `scale` | The map scale reported by the service. |


## parcel_798_map_report_20261211T155740662191Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](parcel_798_map_report_20261211T155740662191Z.metadata.json)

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


## parcel_798_plot_info_20261211T155740662191Z.html

Readable parcel and current-holder information, followed by historical orders. The .html filename contains mostly plain text.

[Open this file](parcel_798_plot_info_20261211T155740662191Z.html)

## parcel_798_plot_info_20261211T155740662191Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](parcel_798_plot_info_20261211T155740662191Z.metadata.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `metadata_kind` | Explains that this receipt was made by our project. |
| `source` | The website or service that supplied this information. |
| `source_url` | The exact internet address used for the request. |
| `requested_at_utc` | When we sent the request, using UTC time. |
| `context` | Our request choices and scope: for example date, image layer, or map rectangle. |
| `request_method` | GET requests a URL; POST can send search fields in a request body. |
| `request_body_utf8` | The exact text of search fields sent with a request. |
| `status` | Whether the download request succeeded or failed. Content still needs checking. |
| `http_status` | The website's response code. 200 usually means the request was served; 401 means authorization is needed. |
| `content_type` | What kind of content the server said it sent, such as JSON, HTML, or PNG. |
| `final_url` | The address that actually served the response, after any redirects. |
| `response_date` | The date/time reported in the server's response headers. |
| `retrieved_at_utc` | When the reply was received, using UTC time. |
| `file` | The saved file's address inside this project. |
| `bytes` | The size of the saved reply. |
| `sha256` | A fingerprint used to check whether the file bytes changed; it does not prove the source is true. |


## portal_home_20261211T155514557892Z.html

A saved copy of the official map website's homepage, used to find its publicly published client script.

[Open this file](portal_home_20261211T155514557892Z.html)

## portal_home_20261211T155514557892Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](portal_home_20261211T155514557892Z.metadata.json)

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


## public_portal_client_20261211T155609603930Z.js

JavaScript supplied by the website, not code we wrote. It helped identify the public read-only request formats. Keep it unchanged as supporting evidence.

[Open this file](public_portal_client_20261211T155609603930Z.js)

## public_portal_client_20261211T155609603930Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](public_portal_client_20261211T155609603930Z.metadata.json)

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

