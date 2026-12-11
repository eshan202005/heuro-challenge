-- One table per concept. source_id links each record to its evidence.
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE SCHEMA IF NOT EXISTS heuro;
SET search_path TO heuro,public;
-- sources: separate records for this concept.
CREATE TABLE IF NOT EXISTS sources (
    source_id TEXT PRIMARY KEY,
    source_name TEXT NOT NULL,
    source_url TEXT,
    accessed_at TEXT,
    raw_path TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    status TEXT NOT NULL,
    method TEXT,
    parent_source_id TEXT REFERENCES sources(source_id)
);

-- states: separate records for this concept.
CREATE TABLE IF NOT EXISTS states (
    state_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    official_code TEXT NOT NULL UNIQUE,
    source_id TEXT NOT NULL REFERENCES sources(source_id)
);

-- districts: separate records for this concept.
CREATE TABLE IF NOT EXISTS districts (
    district_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    official_code TEXT NOT NULL UNIQUE,
    state_id TEXT NOT NULL REFERENCES states(state_id),
    source_id TEXT NOT NULL REFERENCES sources(source_id)
);

-- tehsils: separate records for this concept.
CREATE TABLE IF NOT EXISTS tehsils (
    tehsil_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    official_code TEXT NOT NULL UNIQUE,
    district_id TEXT NOT NULL REFERENCES districts(district_id),
    source_id TEXT NOT NULL REFERENCES sources(source_id)
);

-- villages: separate records for this concept.
CREATE TABLE IF NOT EXISTS villages (
    village_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    name_original TEXT,
    official_code TEXT NOT NULL UNIQUE,
    tehsil_id TEXT NOT NULL REFERENCES tehsils(tehsil_id),
    source_id TEXT NOT NULL REFERENCES sources(source_id)
);

-- locations: separate records for this concept.
CREATE TABLE IF NOT EXISTS locations (
    location_id TEXT PRIMARY KEY,
    latitude DOUBLE PRECISION NOT NULL CHECK(latitude BETWEEN -90 AND 90),
    longitude DOUBLE PRECISION NOT NULL CHECK(longitude BETWEEN -180 AND 180),
    basis TEXT NOT NULL,
    quality TEXT NOT NULL,
    source_crs TEXT NOT NULL,
    source_id TEXT NOT NULL REFERENCES sources(source_id)
);

-- parcels: separate records for this concept.
CREATE TABLE IF NOT EXISTS parcels (
    parcel_id TEXT PRIMARY KEY,
    khasra_no TEXT NOT NULL,
    khata_no TEXT NOT NULL,
    gata_unique_code TEXT NOT NULL UNIQUE,
    village_id TEXT NOT NULL REFERENCES villages(village_id),
    area_recorded NUMERIC NOT NULL CHECK(area_recorded>=0),
    area_unit TEXT NOT NULL,
    area_ha NUMERIC NOT NULL CHECK(area_ha>=0),
    area_m2 NUMERIC NOT NULL CHECK(area_m2>=0),
    geometry_json TEXT,
    geometry_status TEXT NOT NULL,
    reference_location_id TEXT NOT NULL REFERENCES locations(location_id),
    source_envelope_json TEXT,
    source_crs TEXT,
    source_id TEXT NOT NULL REFERENCES sources(source_id),
    UNIQUE(village_id,khasra_no)
);

-- owners: separate records for this concept.
CREATE TABLE IF NOT EXISTS owners (
    owner_id TEXT PRIMARY KEY,
    owner_name TEXT NOT NULL,
    owner_name_original TEXT NOT NULL,
    owner_name_latin TEXT,
    owner_name_script TEXT NOT NULL,
    owner_type TEXT,
    guardian_text TEXT,
    residence_text TEXT,
    source_id TEXT NOT NULL REFERENCES sources(source_id)
);

-- ownership: separate records for this concept.
CREATE TABLE IF NOT EXISTS ownership (
    ownership_id TEXT PRIMARY KEY,
    parcel_id TEXT NOT NULL REFERENCES parcels(parcel_id),
    owner_id TEXT NOT NULL REFERENCES owners(owner_id),
    source_order INTEGER NOT NULL,
    share_numerator INTEGER CHECK(share_numerator>=0),
    share_denominator INTEGER CHECK(share_denominator>0),
    share_area_ha NUMERIC CHECK(share_area_ha>=0),
    source_id TEXT NOT NULL REFERENCES sources(source_id),
    UNIQUE(parcel_id,owner_id)
);

-- infrastructure: separate records for this concept.
CREATE TABLE IF NOT EXISTS infrastructure (
    asset_id TEXT PRIMARY KEY,
    osm_type TEXT NOT NULL,
    osm_id TEXT NOT NULL,
    asset_type TEXT NOT NULL,
    name TEXT NOT NULL,
    name_original TEXT,
    canonical_ref TEXT,
    aliases_json TEXT NOT NULL,
    geometry_json TEXT NOT NULL,
    distance_m DOUBLE PRECISION NOT NULL CHECK(distance_m>=0),
    distance_basis TEXT NOT NULL,
    reference_location_id TEXT NOT NULL REFERENCES locations(location_id),
    tags_json TEXT NOT NULL,
    source_id TEXT NOT NULL REFERENCES sources(source_id),
    UNIQUE(osm_type,osm_id)
);

-- climate_observations: separate records for this concept.
CREATE TABLE IF NOT EXISTS climate_observations (
    observation_id TEXT PRIMARY KEY,
    parcel_id TEXT NOT NULL REFERENCES parcels(parcel_id),
    location_id TEXT NOT NULL REFERENCES locations(location_id),
    observation_date DATE NOT NULL,
    temp_c DOUBLE PRECISION,
    precip_mm DOUBLE PRECISION,
    solar_kwh_m2 DOUBLE PRECISION,
    time_standard TEXT NOT NULL,
    scope TEXT NOT NULL,
    source_id TEXT NOT NULL REFERENCES sources(source_id),
    UNIQUE(location_id,observation_date,source_id)
);

-- satellite_images: separate records for this concept.
CREATE TABLE IF NOT EXISTS satellite_images (
    image_id TEXT PRIMARY KEY,
    parcel_id TEXT NOT NULL REFERENCES parcels(parcel_id),
    observation_date DATE NOT NULL,
    layer TEXT NOT NULL,
    image_path TEXT NOT NULL,
    coverage_json TEXT NOT NULL,
    ndvi DOUBLE PRECISION,
    land_cover TEXT,
    scope TEXT NOT NULL,
    source_id TEXT NOT NULL REFERENCES sources(source_id)
);

-- provenance: separate records for this concept.
CREATE TABLE IF NOT EXISTS provenance (
    provenance_id TEXT PRIMARY KEY,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    field_name TEXT NOT NULL,
    original_value TEXT NOT NULL,
    normalized_value TEXT NOT NULL,
    rule TEXT NOT NULL,
    source_id TEXT NOT NULL REFERENCES sources(source_id),
    locator TEXT,
    quality TEXT NOT NULL
);

-- graph_nodes: separate records for this concept.
CREATE TABLE IF NOT EXISTS graph_nodes (
    node_id TEXT PRIMARY KEY,
    node_type TEXT NOT NULL,
    label TEXT NOT NULL,
    properties_json TEXT NOT NULL,
    source_id TEXT NOT NULL REFERENCES sources(source_id)
);

-- graph_edges: separate records for this concept.
CREATE TABLE IF NOT EXISTS graph_edges (
    edge_id TEXT PRIMARY KEY,
    source_node TEXT NOT NULL REFERENCES graph_nodes(node_id),
    relation TEXT NOT NULL,
    target_node TEXT NOT NULL REFERENCES graph_nodes(node_id),
    properties_json TEXT NOT NULL,
    source_id TEXT NOT NULL REFERENCES sources(source_id),
    UNIQUE(source_node,relation,target_node)
);

ALTER TABLE locations ADD COLUMN IF NOT EXISTS geom geometry(Point,4326);
ALTER TABLE parcels ADD COLUMN IF NOT EXISTS geom geometry(Geometry,4326);
ALTER TABLE parcels ADD COLUMN IF NOT EXISTS reference_geom geometry(Point,4326);
ALTER TABLE parcels ADD COLUMN IF NOT EXISTS source_bounds_geom geometry(Polygon,32644);
ALTER TABLE infrastructure ADD COLUMN IF NOT EXISTS geom geometry(Geometry,4326);
ALTER TABLE satellite_images ADD COLUMN IF NOT EXISTS footprint geometry(Polygon,4326);
CREATE INDEX IF NOT EXISTS infrastructure_geom_idx ON infrastructure USING GIST(geom);
CREATE INDEX IF NOT EXISTS parcel_reference_idx ON parcels USING GIST(reference_geom);
CREATE INDEX IF NOT EXISTS provenance_lookup_idx ON provenance(entity_type,entity_id,field_name);
