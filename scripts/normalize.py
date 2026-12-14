# BEGINNER READING NOTES
# Parses saved text/HTML, JSON and OSM XML; combines the disclosed manual share CSV;
# standardizes units/IDs/names; builds separate tables and field provenance; writes
# CSV/JSON/GeoJSON.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Read unchanged evidence and create clean, separate entity tables.

Run with the project virtual environment: python scripts/normalize.py
Unknown exact geometry/NDVI remain None, which becomes SQL NULL later.
"""

import csv
from decimal import Decimal
from fractions import Fraction
import json
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

from pyproj import Transformer
from shapely.geometry import LineString, Point, Polygon, box, mapping
from shapely import transform

from project import ROOT, PARCEL_ID, clean_text, clean_identifier, canonical_road_ref, dump_json, load_json, latest_capture, sha256, source_id


# Easy explanation: Convert the recorded land area into hectares and square metres. Refuse an
# unknown unit or an undocumented bigha conversion.
def area_values(value, unit, bigha_m2=None):
    # A bigha conversion needs an explicitly documented local factor. Never guess.
    amount = Decimal(clean_identifier(value))
    if amount < 0:
        raise ValueError("Area cannot be negative")
    unit = clean_text(unit).lower()
    if unit in {"hectare", "hectares", "ha", "हेक्टेयर", "हे०"}:
        square_metres = amount * 10000
    elif unit in {"m2", "sq m", "square metre", "square metres"}:
        square_metres = amount
    elif unit == "bigha" and bigha_m2 is not None:
        square_metres = amount * Decimal(str(bigha_m2))
    else:
        raise ValueError("Unknown area unit or undocumented bigha factor")
    return float(square_metres / 10000), float(square_metres)


# Easy explanation: Return a missing value for the source missing-data marker; otherwise keep
# the number and convert solar energy when requested.
def climate_value(value, fill, solar=False):
    # Missing is not zero. The source's solar unit is MJ/m2/day, so divide by 3.6.
    if value is None or value == fill:
        return None
    return float(Decimal(str(value)) / Decimal("3.6")) if solar else float(value)


# Easy explanation: Read the saved HTML report one table cell at a time, collecting complete
# rows for village verification.
class ReportRows(HTMLParser):
    """Read complete cells of the saved official village report."""
    # Easy explanation: Start with an empty list of report rows and no active row or cell.
    def __init__(self):
        super().__init__(); self.rows = []; self.row = None; self.cell = None

    # Easy explanation: When a table row or cell begins, start collecting its contents.
    def handle_starttag(self, tag, attrs):
        if tag == "tr": self.row = []
        if tag in {"td", "th"} and self.row is not None: self.cell = []

    # Easy explanation: Add readable webpage text to the cell currently being collected.
    def handle_data(self, text):
        if self.cell is not None: self.cell.append(text)

    # Easy explanation: When a cell ends, clean and save it; when a row ends, save the complete
    # row.
    def handle_endtag(self, tag):
        if tag in {"td", "th"} and self.cell is not None:
            self.row.append(clean_text("".join(self.cell))); self.cell = None
        if tag == "tr" and self.row is not None:
            self.rows.append(self.row); self.row = None


# Easy explanation: Read only the current-holder section before historical orders; extract
# numbered names, guardians and residence text.
def parse_holders(text):
    # Read only CURRENT holders, before historical orders. A former name is not a
    # second current owner. We preserve the listed name, including source annotations.
    section = text.split("Owner Details", 1)[1].split("Order Description", 1)[0]
    pattern = r"(?m)^\s*(\d+)\s*:-\s*नाम\s*:\s*(.*?)\s+संरक्षक का नाम\s*:\s*(.*?)\s+निवास स्थान\s*:\s*(.*?)\s*$"
    return [{"source_order": int(n), "name_original": name, "guardian_original": guardian, "residence_original": residence}
            for n, name, guardian, residence in re.findall(pattern, section)]


# Easy explanation: Read saved evidence, extract and standardize records, track field
# provenance, then write CSV, canonical JSON and GeoJSON.
def main():
    # Each table is a list of labelled records. CSVs and the database use the same model.
    tables = {name: [] for name in ["sources", "states", "districts", "tehsils", "villages", "locations", "parcels", "owners", "ownership", "infrastructure", "climate_observations", "satellite_images", "provenance"]}
    inventory = load_json(ROOT / "outputs/raw_data_inventory.json")
    validations = {r.get("file"): r["validation"] for r in inventory["captures"]}
    source_lookup = {}
    for receipt in sorted((ROOT / "data/raw").rglob("*.metadata.json")):
        meta = load_json(receipt)
        relative = meta.get("file")
        if not relative: continue
        if sha256(ROOT / relative) != meta["sha256"]:
            raise ValueError(f"Raw evidence changed: {relative}")
        sid = source_id(relative); source_lookup[relative] = sid
        tables["sources"].append({"source_id": sid, "source_name": meta["source"], "source_url": meta.get("source_url"),
            "accessed_at": meta.get("retrieved_at_utc", meta.get("downloaded_at_utc", meta.get("saved_at_utc"))),
            "raw_path": relative, "sha256": meta["sha256"], "status": validations.get(relative, "supporting_evidence"),
            "method": meta.get("acquisition_method", meta.get("request_method", "documented request")), "parent_source_id": None})

    # Keep the company brief and manually checked share transcription as explicit sources.
    for relative, name, parent in [
        ("data/reference/challenge.pdf", "Company-supplied challenge", None),
        ("data/manual/ownership_shares.csv", "Manually transcribed ownership fractions, PDF page 1", source_id("data/raw/bhulekh/mataur_118661_khasra_798_khatauni_2026-12-11.pdf")),
    ]:
        sid = source_id(relative); source_lookup[relative] = sid
        tables["sources"].append({"source_id": sid, "source_name": name, "source_url": None, "accessed_at": None,
            "raw_path": relative, "sha256": sha256(ROOT / relative), "status": "provided_document" if parent is None else "checked_transcription",
            "method": "Provided PDF" if parent is None else "Manual transcription, checked by share/area totals and PDF row order", "parent_source_id": parent})

    # Easy explanation: Find the internal source ID for this saved evidence file.
    def sid(path): return source_lookup[path.relative_to(ROOT).as_posix()]

    # Easy explanation: Add one cleaned table row and make a provenance receipt for each of its
    # fields, including its original value, rule and source.
    def record(table, key, row, evidence, originals=None, rules=None, locator="", status="source_recorded", field_sources=None):
        # A provenance row is the receipt for ONE cleaned field. Source URL/time
        # are available through its source_id link; original values are never discarded.
        row["source_id"] = evidence
        tables[table].append(row)
        originals, rules, field_sources = originals or {}, rules or {}, field_sources or {}
        for field, value in row.items():
            if field == "source_id": continue
            original = originals.get(field)
            rule = rules.get(field, "Internal/model value derived from the cited record" if field not in originals else "Preserve source value")
            if value is None: rule = rules.get(field, "Unavailable: preserve explicit null")
            tables["provenance"].append({"provenance_id": f"PV_{len(tables['provenance'])+1:06d}", "entity_type": table,
                "entity_id": str(row[key]), "field_name": field, "original_value": json.dumps(original, ensure_ascii=False),
                "normalized_value": json.dumps(value, ensure_ascii=False), "rule": rule, "source_id": field_sources.get(field, evidence),
                "locator": locator, "quality": "unknown" if value is None else status})

    study = load_json(ROOT / "data/study_area.json")
    assignment_source = source_lookup["data/reference/challenge.pdf"]
    dashboard = latest_capture("geodashboard", "sardhana_00732_", ".html")
    parser = ReportRows(); parser.feed(dashboard.read_text(encoding="utf-8"))
    matching = [r for r in parser.rows if "118661" in r]
    if len(matching) != 1 or matching[0][1:3] != ["Meerut", "Sardhana"]:
        raise ValueError("Village verification row does not match study")
    village_hi = matching[0][3]
    record("states", "state_id", {"state_id": "State_09", "name": "Uttar Pradesh", "official_code": "09"}, assignment_source,
           {"name": "Uttar Pradesh", "official_code": "09"}, locator="Study area table", status="assignment_provided")
    record("districts", "district_id", {"district_id": "District_138", "name": "Meerut", "official_code": "138", "state_id": "State_09"}, sid(dashboard),
           {"name": matching[0][1], "official_code": "138"}, locator="District URL parameter and village row 118661")
    record("tehsils", "tehsil_id", {"tehsil_id": "Tehsil_00732", "name": "Sardhana", "official_code": "00732", "district_id": "District_138"}, sid(dashboard),
           {"name": matching[0][2], "official_code": "00732"}, locator="Tehsil URL parameter and village row 118661")
    record("villages", "village_id", {"village_id": "Village_118661", "name": "Mataur", "name_original": village_hi,
        "official_code": "118661", "tehsil_id": "Tehsil_00732"}, sid(dashboard),
        {"name": village_hi, "name_original": village_hi, "official_code": matching[0][4]},
        {"name": "Explicit study-area alias map: मटौर / MATAUR -> Mataur; preserve Hindi separately"}, locator="Village row 118661")

    info_path = latest_capture("bhunaksha", "parcel_798_plot_info_", ".html")
    text = info_path.read_text(encoding="utf-8")
    header = re.search(r"Khata No:\s*(\d+)\s+Plot No:\s*(\S+)\s+Area\s*:\s*([\d.]+)\s+(\w+)", text)
    if not header: raise ValueError("Parcel header was not recognized")
    khata, khasra, area_original, unit_original = header.groups()
    if clean_identifier(khasra) != "798": raise ValueError("Unexpected parcel")
    area_ha, area_m2 = area_values(area_original, unit_original)
    lookup_path = latest_capture("bhunaksha", "parcel_798_geometry_lookup_", ".json")
    ref_path = latest_capture("bhunaksha", "mataur_map_reference_", ".json")
    error_path = latest_capture("bhunaksha", "parcel_798_geometry_", ".error-body")
    geometry_error = load_json(error_path).get("error", "Authorization required")
    bounds, reference = load_json(lookup_path), load_json(ref_path)
    if reference["crs"] != "EPSG:32644": raise ValueError("Unexpected source CRS; review transformation")
    x, y = (bounds["minx"] + bounds["maxx"]) / 2, (bounds["miny"] + bounds["maxy"]) / 2
    to_wgs = Transformer.from_crs(reference["crs"], "EPSG:4326", always_xy=True)
    to_local = Transformer.from_crs("EPSG:4326", reference["crs"], always_xy=True)
    lon, lat = to_wgs.transform(x, y)
    reference_point = Point(x, y)
    envelope = mapping(box(bounds["minx"], bounds["miny"], bounds["maxx"], bounds["maxy"]))
    record("locations", "location_id", {"location_id": "Location_parcel_reference", "latitude": lat, "longitude": lon,
        "basis": "official_plot_envelope_midpoint", "quality": "estimated", "source_crs": reference["crs"]}, sid(lookup_path),
        {"latitude": [bounds["miny"], bounds["maxy"]], "longitude": [bounds["minx"], bounds["maxx"]], "source_crs": reference["crs"]},
        {"latitude": "Average source Y bounds; transform EPSG:32644 -> EPSG:4326; NOT surveyed centroid", "longitude": "Average source X bounds; transform EPSG:32644 -> EPSG:4326; NOT surveyed centroid"}, locator="minx/miny/maxx/maxy; CRS in map-reference response", status="estimated", field_sources={"source_crs": sid(ref_path)})
    record("locations", "location_id", {"location_id": "Location_climate_request", "latitude": 29.1378, "longitude": 77.7162,
        "basis": "assignment_village_reference_used_in_NASA_request", "quality": "approximate_village_reference", "source_crs": "EPSG:4326"}, assignment_source,
        {"latitude": 29.1378, "longitude": 77.7162}, locator="Supplied NASA API URL", status="assignment_provided")
    record("parcels", "parcel_id", {"parcel_id": PARCEL_ID, "khasra_no": clean_identifier(khasra), "khata_no": clean_identifier(khata),
        "gata_unique_code": study["selected_parcel"]["gata_unique_code"], "village_id": "Village_118661", "area_recorded": float(Decimal(area_original)),
        "area_unit": "hectare", "area_ha": area_ha, "area_m2": area_m2, "geometry_json": None, "geometry_status": "exact_polygon_requires_authorization",
        "reference_location_id": "Location_parcel_reference", "source_envelope_json": json.dumps(envelope), "source_crs": reference["crs"]}, sid(info_path),
        {"khasra_no": khasra, "khata_no": khata, "gata_unique_code": study["selected_parcel"]["gata_unique_code"], "area_recorded": area_original, "area_unit": unit_original, "area_ha": area_original, "area_m2": area_original,
         "source_envelope_json": {k: bounds[k] for k in ["minx", "miny", "maxx", "maxy"]}, "source_crs": reference["crs"],
         "geometry_json": geometry_error, "geometry_status": geometry_error},
        {"area_m2": "Decimal hectares multiplied by 10000", "area_unit": "Hectare -> canonical hectare", "geometry_json": "Exact vector service returned 401; do not replace polygon with its enclosing rectangle", "geometry_status": "Preserve the authorization-required status rather than inventing geometry"}, locator="Parcel header; bounds/reference responses; 401 error body for unknown geometry", field_sources={"geometry_json": sid(error_path), "geometry_status": sid(error_path), "source_envelope_json": sid(lookup_path), "source_crs": sid(ref_path), "gata_unique_code": source_lookup["data/raw/bhulekh/mataur_118661_khasra_798_khatauni_2026-12-11.pdf"]})

    holders = parse_holders(text)
    with (ROOT / "data/manual/ownership_shares.csv").open(encoding="utf-8-sig", newline="") as handle:
        shares = {int(r["source_order"]): r for r in csv.DictReader(handle)}
    if len(holders) != 16 or set(shares) != {h["source_order"] for h in holders}:
        raise ValueError("Current holders and checked share transcription do not match")
    share_source = source_lookup["data/manual/ownership_shares.csv"]
    for h in holders:
        n = h["source_order"]; owner_id = f"Owner_118661_{khata}_{n:03d}"
        row = {"owner_id": owner_id, "owner_name": clean_text(h["name_original"]), "owner_name_original": h["name_original"],
               "owner_name_latin": None, "owner_name_script": "Devanagari", "owner_type": "individual_record_entry",
               "guardian_text": clean_text(h["guardian_original"]), "residence_text": clean_text(h["residence_original"])}
        record("owners", "owner_id", row, sid(info_path),
            {"owner_name": h["name_original"], "owner_name_original": h["name_original"], "guardian_text": h["guardian_original"], "residence_text": h["residence_original"]},
            {"owner_name": "NFC Unicode, remove invisible joiners, collapse whitespace; retain source name/annotations; no guessed Latin spelling",
             "owner_id": "Internal ID uses village, Khata, and current-holder row number; not a government person ID"}, locator=f"Current holder entry {n}")
        s = shares[n]
        record("ownership", "ownership_id", {"ownership_id": f"OWN_{n:03d}", "parcel_id": PARCEL_ID, "owner_id": owner_id,
               "source_order": n, "share_numerator": int(s["numerator"]), "share_denominator": int(s["denominator"]), "share_area_ha": float(Decimal(s["area_ha"]))}, share_source,
               {"share_numerator": s["numerator"], "share_denominator": s["denominator"], "share_area_ha": s["area_ha"]}, locator=f"Bhulekh PDF page 1, holder/share item {n}", status="checked_transcription")
    if sum((Fraction(r["share_numerator"], r["share_denominator"]) for r in tables["ownership"]), Fraction(0)) != 1:
        raise ValueError("Ownership fractions do not total one")
    if sum(Decimal(str(r["share_area_ha"])) for r in tables["ownership"]) != Decimal(str(area_ha)):
        raise ValueError("Ownership area shares do not total recorded parcel area")

    osm_path = latest_capture("osm", "mataur_surroundings_", ".osm")
    osm = ET.parse(osm_path).getroot()
    coordinates = {e.get("id"): (float(e.get("lon")), float(e.get("lat"))) for e in osm.findall("node")}
    seen = set()
    for element in osm:
        kind, oid = element.tag, element.get("id")
        tags = {t.get("k"): t.get("v") for t in element.findall("tag")}
        if kind not in {"node", "way"}: continue
        asset_type = None
        if tags.get("railway") in {"station", "halt"}: asset_type = "railway_station"
        elif kind == "way" and "highway" in tags: asset_type = "road"
        elif kind == "way" and tags.get("railway") in {"rail", "light_rail", "narrow_gauge", "tram"}: asset_type = "railway_line"
        elif kind == "way" and "waterway" in tags: asset_type = "canal" if tags["waterway"] == "canal" else "waterway"
        if asset_type is None: continue
        aid = f"OSM_{kind}_{oid}"
        if aid in seen: continue
        seen.add(aid)
        if kind == "node": geom = Point(coordinates[oid])
        else:
            refs = [n.get("ref") for n in element.findall("nd")]
            if any(n not in coordinates for n in refs): raise ValueError(f"Missing OSM way coordinates: {aid}")
            pts = [coordinates[n] for n in refs]
            if len(pts) < 2: continue
            geom = Polygon(pts) if asset_type == "railway_station" and pts[0] == pts[-1] else LineString(pts)
        current_ref = canonical_road_ref(tags["ref"]) if tags.get("ref") and asset_type == "road" else tags.get("ref")
        old_ref = canonical_road_ref(tags["ref:old"]) if tags.get("ref:old") else None
        name = clean_text(tags["name"]) if tags.get("name") else current_ref or f"Unnamed {asset_type} ({kind}/{oid})"
        aliases = list(dict.fromkeys(clean_text(v) for v in [tags.get("alt_name"), tags.get("name:hi"), old_ref] if v and v != name))
        distance = float(reference_point.distance(transform(geom, to_local.transform, interleaved=False)))
        row = {"asset_id": aid, "osm_type": kind, "osm_id": oid, "asset_type": asset_type, "name": name,
            "name_original": tags.get("name"), "canonical_ref": current_ref, "aliases_json": json.dumps(aliases, ensure_ascii=False),
            "geometry_json": json.dumps(mapping(geom)), "distance_m": distance,
            "distance_basis": "estimated official-envelope midpoint to mapped geometry; straight-line EPSG:32644 metres",
            "reference_location_id": "Location_parcel_reference", "tags_json": json.dumps(tags, ensure_ascii=False)}
        record("infrastructure", "asset_id", row, sid(osm_path),
            {"name": tags.get("name", tags.get("ref")), "name_original": tags.get("name"), "canonical_ref": tags.get("ref"), "aliases_json": [tags.get("alt_name"), tags.get("name:hi"), tags.get("ref:old")], "tags_json": tags},
            {"name": "Clean source name; otherwise source reference; otherwise explicitly generated unnamed label",
             "canonical_ref": "Format source NH references as NH-<number>; preserve source ref:old as alias on that same feature",
             "distance_m": "Project source geometry to EPSG:32644; minimum planar distance from estimated bounds midpoint; not travel/boundary distance",
             "asset_id": "Deduplicate only by OSM object type and ID; keep distinct road segments separate"}, locator=f"/{kind}[@id='{oid}']", status="derived_from_mapped_geometry")

    power_path = latest_capture("nasa_power", "mataur_daily_", ".json")
    power = load_json(power_path); params = power["properties"]["parameter"]; fill = power["header"]["fill_value"]
    if power["parameters"]["ALLSKY_SFC_SW_DWN"]["units"] != "MJ/m^2/day": raise ValueError("Solar unit changed; review conversion")
    for day in sorted(params["T2M"]):
        iso = f"{day[:4]}-{day[4:6]}-{day[6:]}"
        originals = {"temp_c": params["T2M"][day], "precip_mm": params["PRECTOTCORR"][day], "solar_kwh_m2": params["ALLSKY_SFC_SW_DWN"][day], "observation_date": day}
        row = {"observation_id": f"NASA_POWER_{day}", "parcel_id": PARCEL_ID, "location_id": "Location_climate_request", "observation_date": iso,
            "temp_c": climate_value(originals["temp_c"], fill), "precip_mm": climate_value(originals["precip_mm"], fill),
            "solar_kwh_m2": climate_value(originals["solar_kwh_m2"], fill, solar=True), "time_standard": power["header"]["time_standard"],
            "scope": "NASA gridded daily data requested at assignment village coordinate; not a parcel sensor"}
        record("climate_observations", "observation_id", row, sid(power_path), originals,
            {"solar_kwh_m2": "If fill marker: NULL; otherwise MJ/m2/day divided by 3.6 -> kWh/m2 for this daily interval",
             "temp_c": "Keep Celsius; source fill marker -> NULL", "precip_mm": "Keep daily-interval mm amount (source mm/day); zero is valid; fill -> NULL",
             "observation_date": "YYYYMMDD -> ISO YYYY-MM-DD"}, locator=f"properties.parameter.*.{day}")

    for path in sorted((ROOT / "data/raw/gibs").glob("*.png")):
        if "legend" in path.name: continue
        meta = load_json(path.with_suffix(".metadata.json")); context = meta["context"]
        date = context["requested_date"]; layer = context["layer"]
        row = {"image_id": "Image_" + ("NDVI" if "NDVI" in layer else "TrueColor") + "_" + date.replace("-", ""),
            "parcel_id": PARCEL_ID, "observation_date": date, "layer": layer, "image_path": path.relative_to(ROOT).as_posix(),
            "coverage_json": json.dumps(mapping(box(*context["bbox"]))), "ndvi": None, "land_cover": None,
            "scope": "Village-window browse imagery; date is requested product date; NDVI is rolling 8-day; no exact parcel measurement"}
        record("satellite_images", "image_id", row, sid(path), {"observation_date": date, "layer": layer, "coverage_json": context["bbox"]},
            {"ndvi": "Rendered RGB browse image is not an exact scientific scalar; keep NULL", "land_cover": "Not acquired; keep NULL"}, locator="Image response and adjacent request receipt")

    processed = ROOT / "data/processed"; processed.mkdir(exist_ok=True)
    for table, rows in tables.items():
        if not rows: continue
        with (processed / f"{table}.csv").open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    dump_json(processed / "canonical_data.json", tables)
    dump_json(processed / "infrastructure.geojson", {"type": "FeatureCollection", "features": [
        {"type": "Feature", "id": r["asset_id"], "geometry": json.loads(r["geometry_json"]),
         "properties": {k: v for k, v in r.items() if k not in {"geometry_json", "tags_json"}}} for r in tables["infrastructure"]]})
    summary = {"tables": {name: len(rows) for name, rows in tables.items()}, "parcel_id": PARCEL_ID,
        "estimated_reference_point": {"longitude": lon, "latitude": lat, "basis": "official plot envelope midpoint; not surveyed centroid"},
        "exact_polygon": None, "raw_files_modified": False}
    dump_json(ROOT / "outputs/normalization_report.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return tables


if __name__ == "__main__":
    main()
