# Easy file notes: geodashboard

This folder holds the official village-verification report and its receipt. We checked the full row for Mataur, code 118661.

JSON stores labelled information. A `.metadata.json` file is our download receipt. It is different from the actual source data.

These notes are beside the files because JSON has no comment syntax, and the original source bytes must stay unchanged.

Long filename numbers record the download time; Z means UTC. They keep different captures separate.

## sardhana_00732_20261211T154923869875Z.html

The original official verification report webpage. The complete Mataur 118661 row identifies its district and tehsil.

[Open this file](sardhana_00732_20261211T154923869875Z.html)

## sardhana_00732_20261211T154923869875Z.metadata.json

A download receipt for the file with the same name before `.metadata.json`: where it came from, when we collected it, and how to check its fingerprint.

[Open this file](sardhana_00732_20261211T154923869875Z.metadata.json)

Labels explained:

| Label inside the JSON | Easy meaning |
| --- | --- |
| `source` | The website or service that supplied this information. |
| `source_url` | The exact internet address used for the request. |
| `requested_at_utc` | When we sent the request, using UTC time. |
| `metadata_kind` | Explains that this receipt was made by our project. |
| `http_status` | The website's response code. 200 usually means the request was served; 401 means authorization is needed. |
| `final_url` | The address that actually served the response, after any redirects. |
| `content_type` | What kind of content the server said it sent, such as JSON, HTML, or PNG. |
| `retrieved_at_utc` | When the reply was received, using UTC time. |
| `status` | Whether the download request succeeded or failed. Content still needs checking. |
| `file` | The saved file's address inside this project. |
| `bytes` | The size of the saved reply. |
| `sha256` | A fingerprint used to check whether the file bytes changed; it does not prove the source is true. |
| `contains_target_code` | Quick check for village code 118661. The whole matching row must also be inspected. |
| `note` | An explanation or limitation attached to this check. |

