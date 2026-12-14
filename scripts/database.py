# BEGINNER READING NOTES
# Defines the schema, connects to PostgreSQL or explicit SQLite, loads canonical_data.json
# transactionally, and fills native PostGIS geometry columns.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Create/load the same model in PostGIS or SQLite. Comments explain each step."""

from contextlib import contextmanager
import json
import os
import sqlite3

from project import ROOT, dump_json, load_json

# Each entry lists the columns of ONE concept. The final source_id is its evidence.
SCHEMA = {
    "sources": "source_id TEXT PRIMARY KEY, source_name TEXT NOT NULL, source_url TEXT, accessed_at TEXT, raw_path TEXT NOT NULL, sha256 TEXT NOT NULL, status TEXT NOT NULL, method TEXT, parent_source_id TEXT REFERENCES sources(source_id)",
    "states": "state_id TEXT PRIMARY KEY, name TEXT NOT NULL, official_code TEXT NOT NULL UNIQUE, source_id TEXT NOT NULL REFERENCES sources(source_id)",
    "districts": "district_id TEXT PRIMARY KEY, name TEXT NOT NULL, official_code TEXT NOT NULL UNIQUE, state_id TEXT NOT NULL REFERENCES states(state_id), source_id TEXT NOT NULL REFERENCES sources(source_id)",
    "tehsils": "tehsil_id TEXT PRIMARY KEY, name TEXT NOT NULL, official_code TEXT NOT NULL UNIQUE, district_id TEXT NOT NULL REFERENCES districts(district_id), source_id TEXT NOT NULL REFERENCES sources(source_id)",
    "villages": "village_id TEXT PRIMARY KEY, name TEXT NOT NULL, name_original TEXT, official_code TEXT NOT NULL UNIQUE, tehsil_id TEXT NOT NULL REFERENCES tehsils(tehsil_id), source_id TEXT NOT NULL REFERENCES sources(source_id)",
    "locations": "location_id TEXT PRIMARY KEY, latitude DOUBLE PRECISION NOT NULL CHECK(latitude BETWEEN -90 AND 90), longitude DOUBLE PRECISION NOT NULL CHECK(longitude BETWEEN -180 AND 180), basis TEXT NOT NULL, quality TEXT NOT NULL, source_crs TEXT NOT NULL, source_id TEXT NOT NULL REFERENCES sources(source_id)",
    "parcels": "parcel_id TEXT PRIMARY KEY, khasra_no TEXT NOT NULL, khata_no TEXT NOT NULL, gata_unique_code TEXT NOT NULL UNIQUE, village_id TEXT NOT NULL REFERENCES villages(village_id), area_recorded NUMERIC NOT NULL CHECK(area_recorded>=0), area_unit TEXT NOT NULL, area_ha NUMERIC NOT NULL CHECK(area_ha>=0), area_m2 NUMERIC NOT NULL CHECK(area_m2>=0), geometry_json TEXT, geometry_status TEXT NOT NULL, reference_location_id TEXT NOT NULL REFERENCES locations(location_id), source_envelope_json TEXT, source_crs TEXT, source_id TEXT NOT NULL REFERENCES sources(source_id), UNIQUE(village_id,khasra_no)",
    "owners": "owner_id TEXT PRIMARY KEY, owner_name TEXT NOT NULL, owner_name_original TEXT NOT NULL, owner_name_latin TEXT, owner_name_script TEXT NOT NULL, owner_type TEXT, guardian_text TEXT, residence_text TEXT, source_id TEXT NOT NULL REFERENCES sources(source_id)",
    "ownership": "ownership_id TEXT PRIMARY KEY, parcel_id TEXT NOT NULL REFERENCES parcels(parcel_id), owner_id TEXT NOT NULL REFERENCES owners(owner_id), source_order INTEGER NOT NULL, share_numerator INTEGER CHECK(share_numerator>=0), share_denominator INTEGER CHECK(share_denominator>0), share_area_ha NUMERIC CHECK(share_area_ha>=0), source_id TEXT NOT NULL REFERENCES sources(source_id), UNIQUE(parcel_id,owner_id)",
    "infrastructure": "asset_id TEXT PRIMARY KEY, osm_type TEXT NOT NULL, osm_id TEXT NOT NULL, asset_type TEXT NOT NULL, name TEXT NOT NULL, name_original TEXT, canonical_ref TEXT, aliases_json TEXT NOT NULL, geometry_json TEXT NOT NULL, distance_m DOUBLE PRECISION NOT NULL CHECK(distance_m>=0), distance_basis TEXT NOT NULL, reference_location_id TEXT NOT NULL REFERENCES locations(location_id), tags_json TEXT NOT NULL, source_id TEXT NOT NULL REFERENCES sources(source_id), UNIQUE(osm_type,osm_id)",
    "climate_observations": "observation_id TEXT PRIMARY KEY, parcel_id TEXT NOT NULL REFERENCES parcels(parcel_id), location_id TEXT NOT NULL REFERENCES locations(location_id), observation_date DATE NOT NULL, temp_c DOUBLE PRECISION, precip_mm DOUBLE PRECISION, solar_kwh_m2 DOUBLE PRECISION, time_standard TEXT NOT NULL, scope TEXT NOT NULL, source_id TEXT NOT NULL REFERENCES sources(source_id), UNIQUE(location_id,observation_date,source_id)",
    "satellite_images": "image_id TEXT PRIMARY KEY, parcel_id TEXT NOT NULL REFERENCES parcels(parcel_id), observation_date DATE NOT NULL, layer TEXT NOT NULL, image_path TEXT NOT NULL, coverage_json TEXT NOT NULL, ndvi DOUBLE PRECISION, land_cover TEXT, scope TEXT NOT NULL, source_id TEXT NOT NULL REFERENCES sources(source_id)",
    "provenance": "provenance_id TEXT PRIMARY KEY, entity_type TEXT NOT NULL, entity_id TEXT NOT NULL, field_name TEXT NOT NULL, original_value TEXT NOT NULL, normalized_value TEXT NOT NULL, rule TEXT NOT NULL, source_id TEXT NOT NULL REFERENCES sources(source_id), locator TEXT, quality TEXT NOT NULL",
    "graph_nodes": "node_id TEXT PRIMARY KEY, node_type TEXT NOT NULL, label TEXT NOT NULL, properties_json TEXT NOT NULL, source_id TEXT NOT NULL REFERENCES sources(source_id)",
    "graph_edges": "edge_id TEXT PRIMARY KEY, source_node TEXT NOT NULL REFERENCES graph_nodes(node_id), relation TEXT NOT NULL, target_node TEXT NOT NULL REFERENCES graph_nodes(node_id), properties_json TEXT NOT NULL, source_id TEXT NOT NULL REFERENCES sources(source_id), UNIQUE(source_node,relation,target_node)",
}

# These extra columns are real native PostGIS geometries, not strings pretending
# to be polygons. Exact parcel geom remains NULL when the source is unavailable.
SPATIAL_SQL = """
ALTER TABLE locations ADD COLUMN IF NOT EXISTS geom geometry(Point,4326);
ALTER TABLE parcels ADD COLUMN IF NOT EXISTS geom geometry(Geometry,4326);
ALTER TABLE parcels ADD COLUMN IF NOT EXISTS reference_geom geometry(Point,4326);
ALTER TABLE parcels ADD COLUMN IF NOT EXISTS source_bounds_geom geometry(Polygon,32644);
ALTER TABLE infrastructure ADD COLUMN IF NOT EXISTS geom geometry(Geometry,4326);
ALTER TABLE satellite_images ADD COLUMN IF NOT EXISTS footprint geometry(Polygon,4326);
CREATE INDEX IF NOT EXISTS infrastructure_geom_idx ON infrastructure USING GIST(geom);
CREATE INDEX IF NOT EXISTS parcel_reference_idx ON parcels USING GIST(reference_geom);
CREATE INDEX IF NOT EXISTS provenance_lookup_idx ON provenance(entity_type,entity_id,field_name);
"""

SPATIAL_LOAD = """
UPDATE locations SET geom=ST_SetSRID(ST_MakePoint(longitude,latitude),4326);
UPDATE parcels p SET reference_geom=l.geom FROM locations l WHERE l.location_id=p.reference_location_id;
UPDATE parcels SET geom=CASE WHEN geometry_json IS NULL THEN NULL ELSE ST_SetSRID(ST_GeomFromGeoJSON(geometry_json),4326) END;
UPDATE parcels SET source_bounds_geom=ST_SetSRID(ST_GeomFromGeoJSON(source_envelope_json),32644);
UPDATE infrastructure SET geom=ST_SetSRID(ST_GeomFromGeoJSON(geometry_json),4326);
UPDATE satellite_images SET footprint=ST_SetSRID(ST_GeomFromGeoJSON(coverage_json),4326);
"""


# Easy explanation: Read local database settings from ignored .env and permitted environment
# variables. Keep the password out of reports.
def environment():
    # The real password stays in ignored .env. It is never copied into reports.
    values = {}
    if (ROOT / ".env").exists():
        for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1); values[key] = value
    values.update({k: v for k, v in os.environ.items() if k.startswith("POSTGRES_")})
    return values


# Easy explanation: Open the selected database, provide its connection to the caller, commit
# successful work, roll back failures, and close the connection.
@contextmanager
def connect(backend="postgres"):
    if backend == "sqlite":
        connection = sqlite3.connect(ROOT / "outputs/heuro.sqlite")
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys=ON")
    else:
        import psycopg
        from psycopg.rows import dict_row
        env = environment()
        connection = psycopg.connect(host=env.get("POSTGRES_HOST", "127.0.0.1"), port=int(env.get("POSTGRES_PORT", "5439")),
            dbname=env.get("POSTGRES_DB", "heuro"), user=env.get("POSTGRES_USER", "heuro"), password=env.get("POSTGRES_PASSWORD"),
            connect_timeout=10, row_factory=dict_row)
        connection.execute("SET search_path TO heuro,public")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback(); raise
    finally:
        connection.close()


# Easy explanation: Run a SQL question with values bound separately, then return result rows as
# labelled dictionaries.
def query(connection, sql, params=()):
    # The caller supplies values separately; never build SQL by pasting user data.
    marker = "?" if isinstance(connection, sqlite3.Connection) else "%s"
    return [dict(row) for row in connection.execute(sql.replace("?", marker), params).fetchall()]


# Easy explanation: Insert cleaned records into an allowed table using separately bound values
# rather than pasting data into SQL.
def insert_rows(connection, table, rows):
    if not rows: return
    if table not in SCHEMA: raise ValueError("Unknown table")
    columns = list(rows[0])
    marker = "?" if isinstance(connection, sqlite3.Connection) else "%s"
    sql = f"INSERT INTO {table} ({','.join(columns)}) VALUES ({','.join([marker]*len(columns))})"
    values = [[r[c] for c in columns] for r in rows]
    with _cursor(connection) as cursor:
        cursor.executemany(sql, values)


# Easy explanation: Provide a database cursor for a block of work and close it afterwards.
@contextmanager
def _cursor(connection):
    cursor = connection.cursor()
    try: yield cursor
    finally: cursor.close()


# Easy explanation: Generate readable table-creation SQL for PostgreSQL or SQLite, adding native
# spatial definitions only for PostgreSQL.
def schema_sql(backend):
    intro = "-- One table per concept. source_id links each record to its evidence.\n"
    if backend == "postgres":
        intro += "CREATE EXTENSION IF NOT EXISTS postgis;\nCREATE SCHEMA IF NOT EXISTS heuro;\nSET search_path TO heuro,public;\n"
    # Easy explanation: Break a table definition into readable column lines without splitting
    # commas inside a constraint.
    def readable_columns(columns):
        # Split only between columns, not commas inside CHECK/UNIQUE expressions.
        parts=[];start=0;depth=0
        for i,char in enumerate(columns):
            if char=='(':depth+=1
            elif char==')':depth-=1
            elif char==',' and depth==0:parts.append(columns[start:i].strip());start=i+1
        parts.append(columns[start:].strip())
        return ',\n    '.join(parts)
    result = intro + "\n\n".join(f"-- {name}: separate records for this concept.\nCREATE TABLE IF NOT EXISTS {name} (\n    {readable_columns(columns)}\n);" for name, columns in SCHEMA.items())
    return result + ("\n" + SPATIAL_SQL if backend == "postgres" else "\n")


# Easy explanation: Read canonical_data.json, create tables, replace this project snapshot
# transactionally, load geometry and save counts/version evidence.
def load_database(backend="postgres"):
    tables = load_json(ROOT / "data/processed/canonical_data.json")
    (ROOT / "sql/schema.sql").write_text(schema_sql("postgres"), encoding="utf-8")
    (ROOT / "sql/sqlite_schema.sql").write_text(schema_sql("sqlite"), encoding="utf-8")
    with connect(backend) as connection:
        if backend == "sqlite": connection.executescript(schema_sql(backend))
        else: connection.execute(schema_sql(backend))
        # Only clear our own project tables, in dependency order, inside a transaction.
        # This makes a repeated run replace the project snapshot without duplicates.
        for table in reversed(SCHEMA): connection.execute(f"DELETE FROM {table}")
        for table, rows in tables.items(): insert_rows(connection, table, rows)
        if backend == "postgres": connection.execute(SPATIAL_LOAD)
        counts = {table: query(connection, f"SELECT count(*) AS count FROM {table}")[0]["count"] for table in tables}
        version = query(connection, "SELECT PostGIS_Full_Version() AS version")[0]["version"] if backend == "postgres" else sqlite3.sqlite_version
    dump_json(ROOT / f"outputs/database_{backend}.json", {"backend": backend, "version": version, "row_counts": counts})
    print(f"Loaded {backend}: {counts}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=["postgres", "sqlite"], default="postgres")
    load_database(parser.parse_args().backend)
