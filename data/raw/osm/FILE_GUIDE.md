# Easy file notes: osm

This folder holds OpenStreetMap's map data around the village. Its points and connected points can later become useful infrastructure records.

JSON stores labelled information. A `.metadata.json` file is our download receipt. It is different from the actual source data.

These notes are beside the files because JSON has no comment syntax, and the original source bytes must stay unchanged.

Long filename numbers record the download time; Z means UTC. They keep different captures separate.

## mataur_surroundings_20261211T155447279001Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](mataur_surroundings_20261211T155447279001Z.metadata.json)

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


## mataur_surroundings_20261211T155447279001Z.osm

OpenStreetMap's original map ingredients: points, connected points, groups, coordinates, and tags for roads, railways, waterways, and stations.

[Open this file](mataur_surroundings_20261211T155447279001Z.osm)

Inside the XML: `node` is a point; `way` connects points; `relation` groups map objects; `tag` labels what an object represents. Road pieces are not automatically separate complete roads.
