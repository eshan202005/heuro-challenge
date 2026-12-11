# Easy file notes: nasa_power

This folder holds real daily climate values returned by NASA and a separate receipt. The coordinates are the assignment's village reference point, not a sensor inside the parcel.

JSON stores labelled information. A `.metadata.json` file is our download receipt. It is different from the actual source data.

These notes are beside the files because JSON has no comment syntax, and the original source bytes must stay unchanged.

Long filename numbers record the download time; Z means UTC. They keep different captures separate.

## mataur_daily_20261001_20261031_20261211T155447279001Z.json

Actual daily climate data for October 1-31, 2026. T2M is temperature in C, PRECTOTCORR is rainfall in mm/day, and ALLSKY_SFC_SW_DWN is solar energy in MJ/m2/day.

[Open this file](mataur_daily_20261001_20261031_20261211T155447279001Z.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `type` | The kind of JSON geographic object returned. |
| `geometry` | Location information in a geographic response; null means unavailable in our project selection. |
| `properties` | The data section. In NASA POWER, parameter holds the daily measurement values. |
| `header` | NASA's source information, requested dates, time standard, and missing-value marker. |
| `messages` | Any extra messages returned by the source service. |
| `parameters` | Descriptions and units for the climate measurement names. |
| `times` | An additional labelled value saved in this response; read it with its surrounding record. |


## mataur_daily_20261001_20261031_20261211T155447279001Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](mataur_daily_20261001_20261031_20261211T155447279001Z.metadata.json)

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

