# SQL files explained

- schema.sql: creates the separate concept tables, keys, constraints, native PostGIS geometry columns, and spatial indexes.
- sqlite_schema.sql: creates the portable fallback tables. GeoJSON is stored as text because SQLite here has no PostGIS extension.
- queries.sql: the six required database questions, plus a satellite-reference companion to question 5.

SELECT chooses fields; FROM names a table; JOIN follows a link; WHERE selects the parcel. Question-mark values are bound separately by Python, not pasted into SQL. source_id links every canonical record to evidence. Exact parcel geom stays NULL.
