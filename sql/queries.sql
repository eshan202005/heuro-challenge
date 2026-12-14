-- These queries generate the six required answers from the loaded database.
-- A ? is a separately bound value; database.py adapts it for PostgreSQL.

-- QUESTION 1
-- Follow parcel-to-holder links and include the evidence source. Keep the recorded holder order.
SELECT o.owner_id,o.owner_name,o.owner_name_original,o.owner_name_script,
       o.guardian_text,w.source_order,w.share_numerator,w.share_denominator,w.share_area_ha,
       s.source_url,s.raw_path
FROM ownership w JOIN owners o ON o.owner_id=w.owner_id
JOIN sources s ON s.source_id=o.source_id
WHERE w.parcel_id=? ORDER BY w.source_order;

-- QUESTION 2
-- Return the selected parcel area and estimated location, preserving the unknown exact boundary.
SELECT p.parcel_id,p.khasra_no,p.khata_no,p.gata_unique_code,p.area_recorded,p.area_unit,p.area_ha,p.area_m2,
       p.geometry_status,p.reference_location_id,l.latitude,l.longitude,l.basis,l.quality,
       s.source_url,s.raw_path
FROM parcels p JOIN locations l ON l.location_id=p.reference_location_id
JOIN sources s ON s.source_id=p.source_id WHERE p.parcel_id=?;

-- QUESTION 3
-- Follow parcel -> village -> tehsil -> district -> state using linked identifiers.
SELECT v.name AS village,v.name_original AS village_hindi,v.official_code AS village_code,
       t.name AS tehsil,t.official_code AS tehsil_code,d.name AS district,d.official_code AS district_code,
       st.name AS state,st.official_code AS state_code,s.source_url,s.raw_path
FROM parcels p JOIN villages v ON v.village_id=p.village_id
JOIN tehsils t ON t.tehsil_id=v.tehsil_id JOIN districts d ON d.district_id=t.district_id
JOIN states st ON st.state_id=d.state_id JOIN sources s ON s.source_id=v.source_id
WHERE p.parcel_id=?;

-- QUESTION 4
-- Select mapped features within 5000 metres of the estimated point. Distances are straight-line estimates.
SELECT i.asset_id,i.asset_type,i.name,i.canonical_ref,i.aliases_json,i.distance_m,i.distance_basis,
       i.reference_location_id,s.source_url,s.raw_path
FROM infrastructure i JOIN parcels p ON p.reference_location_id=i.reference_location_id
JOIN sources s ON s.source_id=i.source_id
WHERE p.parcel_id=? AND i.distance_m<=5000 ORDER BY i.distance_m,i.asset_id;

-- QUESTION 5
-- Read daily NASA weather at the supplied village request coordinate, with source references.
SELECT c.observation_id,c.observation_date,c.temp_c,c.precip_mm,c.solar_kwh_m2,c.time_standard,c.scope,
       l.latitude AS requested_latitude,l.longitude AS requested_longitude,s.source_url,s.raw_path
FROM climate_observations c JOIN locations l ON l.location_id=c.location_id
JOIN sources s ON s.source_id=c.source_id WHERE c.parcel_id=? ORDER BY c.observation_date;

-- QUESTION 5B
-- Read image references: paths, dates and layers. Exact parcel NDVI remains unknown.
SELECT i.image_id,i.observation_date,i.layer,i.image_path,i.ndvi,i.land_cover,i.scope,s.source_url,s.raw_path
FROM satellite_images i JOIN sources s ON s.source_id=i.source_id
WHERE i.parcel_id=? ORDER BY i.observation_date,i.image_id;

-- QUESTION 6
-- Return stored graph connections: starting node, relationship, ending node, context and evidence.
SELECT e.edge_id,e.source_node,e.relation,e.target_node,e.properties_json,e.source_id
FROM graph_edges e ORDER BY e.edge_id;
