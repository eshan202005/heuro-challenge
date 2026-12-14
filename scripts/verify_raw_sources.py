# BEGINNER READING NOTES
# Reads saved originals and receipts, checks fingerprints and expected content, and writes the
# raw inventory. No new download is needed.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Check original-file fingerprints and inventory usable and rejected captures.

This validates acquisition, not final answers. It does not normalize raw data.
"""

# These built-in tools read files, check fingerprints, and understand JSON/XML.
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

# Reuse our NASA and OpenStreetMap checks instead of writing them a second time.
from collect_raw_sources import validate_osm, validate_power


# Read a JSON file as labelled Python data. utf-8-sig also accepts a harmless opening text marker.
# Easy explanation: Read a JSON file and turn its labelled contents into Python data; UTF-8
# keeps Hindi readable.
def load_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


# Check existing downloads and write an inventory. This script does not contact the websites.
# Easy explanation: Check saved response fingerprints and content, distinguish usable evidence
# from errors, and write the raw inventory.
def main():
    # Find the project and its raw-data folder.
    root = Path(__file__).resolve().parents[1]
    raw = root / "data" / "raw"
    # Start an empty checklist and a place to store source-specific check results.
    entries = []
    checks = {}
    # Look at every download receipt in every raw-data subfolder.
    for meta_path in sorted(raw.rglob("*.metadata.json")):
        # Read the receipt to learn which source file we should check.
        metadata = load_json(meta_path)
        # Prepare one row for the final checklist.
        entry = {
            "source_group": meta_path.parent.name,
            "metadata_file": meta_path.relative_to(root).as_posix(),
            "source_url": metadata.get("source_url"),
            "http_status": metadata.get("http_status"),
            "file": metadata.get("file"),
            "acquisition_status": metadata.get("status", "downloaded"),
        }
        # A failed connection may leave only a receipt and no reply file. Record that honestly.
        if not entry["file"]:
            entry.update(validation="no_response_body", hash_matches=None)
            entries.append(entry)
            continue
        # Resolve the saved source file's address and require it to stay inside this project.
        path = (root / entry["file"]).resolve()
        if not path.is_relative_to(root):
            raise SystemExit(f"Evidence path escapes project: {path}")
        # Read the unchanged bytes and calculate their fingerprint again.
        body = path.read_bytes()
        actual = hashlib.sha256(body).hexdigest()
        entry.update(bytes=len(body), sha256=actual, hash_matches=actual == metadata["sha256"])
        # Stop if a file differs from its recorded fingerprint; investigate before trusting the checklist.
        if not entry["hash_matches"]:
            raise SystemExit(f"Fingerprint mismatch: {path}")
        # Classify the reply. Website errors and wrong content must not be treated as usable measurements.
        entry["validation"] = "usable_response"
        # 401 means this service requires authorization. Keep the refusal as evidence.
        if metadata.get("http_status") == 401:
            entry.update(validation="authorization_required", note="Original rejection preserved; no authorization bypass attempted.")
        elif metadata.get("status") == "failed":
            entry.update(validation="request_failed", note=metadata.get("error"))
        # A corrected .html filename does not make a failed XML-metadata reply usable.
        # Keep these original directory listings rejected after the extension repair.
        elif (entry["source_group"] == "gibs" and path.suffix == ".html"
              and "product_metadata_" in path.name):
            entry.update(validation="rejected_content", note="Product-metadata request returned HTML; saved with its actual .html format. Original bytes preserved.")
        # Check that a claimed PNG has the expected opening bytes.
        elif path.suffix == ".png":
            if not body.startswith(b"\x89PNG\r\n\x1a\n"):
                entry.update(validation="invalid_image_content")
        # Check that an expected XML document is readable XML, not an error or webpage.
        elif path.suffix == ".xml":
            try:
                doc = ET.fromstring(body)
                if "Exception" in doc.tag or doc.tag.lower().endswith("html"):
                    entry.update(validation="rejected_content", note="Not the requested product XML.")
            except ET.ParseError:
                entry.update(validation="rejected_content", note="Advertised product-metadata URL returned HTML directory listing, not XML metadata.")
        # Check the climate dates and count values that are not NASA's missing-data marker.
        elif entry["source_group"] == "nasa_power" and path.suffix == ".json":
            result = validate_power(metadata, body)
            data = json.loads(body)
            fill = data["header"]["fill_value"]
            result["nonmissing_records_per_parameter"] = {
                name: sum(value != fill and value is not None for value in values.values())
                for name, values in data["properties"]["parameter"].items()
            }
            checks["nasa_power"] = result
            if not result["valid"]:
                raise SystemExit("NASA dates or parameters failed validation")
        # Check the map structure and count its point, line/group, and tag entries.
        elif entry["source_group"] == "osm" and path.suffix == ".osm":
            checks["osm"] = validate_osm(metadata, body)
            if not checks["osm"]["valid"]:
                raise SystemExit("OSM response failed validation")
        # For this selected parcel, count current holders before the historical-order section.
        # The expected 16 entries were checked against the official record earlier.
        if path.name.startswith("parcel_798_plot_info_"):
            text = body.decode("utf-8")
            count = len(re.findall(r"^\d+\s*:-", text.split("Order Description")[0], flags=re.M))
            checks["bhunaksha_current_holder_entries"] = count
            if count != 16 or "Khata No: 00155" not in text or "Plot No: 798" not in text:
                raise SystemExit("Parcel response does not match the expected record")
        entries.append(entry)
    # Count how many replies were usable, rejected, missing, or required authorization.
    statuses = {}
    for entry in entries:
        statuses[entry["validation"]] = statuses.get(entry["validation"], 0) + 1
    # Build the full report, including the remaining data gaps. A matching hash is not proof a source is true.
    inventory = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "original_responses_with_matching_fingerprints": sum(e.get("hash_matches") is True for e in entries),
        "validation_counts": statuses,
        "captures": entries,
        "acquisition_checks": checks,
        "remaining_gaps": [
            "Exact vector parcel polygon: public map image, plot bounds, and EPSG:32644 reference acquired; vector endpoint returns HTTP 401.",
            "No exact numeric parcel NDVI, land-cover class, or satellite elevation raster acquired. GIBS browse imagery, legend, and colour-map metadata are available.",
            "NASA and satellite requests use assignment village-reference coordinates, not a surveyed parcel coordinate.",
        ],
        "optional_sources": "GIBS selected from the assignment's AppEEARS/GIBS alternatives. AppEEARS login and optional Bhuvan were not needed for the selected browse-imagery path.",
    }
    # Write the machine-readable checklist as JSON.
    out = root / "outputs"
    (out / "raw_data_inventory.json").write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # Build a second version as a Markdown table that people can read comfortably.
    lines = ["# Raw-data inventory", "", f"Generated: {inventory['generated_at_utc']}", "",
             f"Original response files with matching SHA-256 fingerprints: {inventory['original_responses_with_matching_fingerprints']}.", "",
             "HTTP success alone does not establish useful data: rejected content and authorization failures are listed separately.", "",
             "| Group | Saved response | Bytes | Validation |", "| --- | --- | ---: | --- |"]
    # Add one clickable row for each saved response.
    for entry in entries:
        file = entry.get("file")
        link = f"[{Path(file).name}](../{file})" if file else "No body received"
        lines.append(f"| {entry['source_group']} | {link} | {entry.get('bytes', 0)} | {entry['validation']} |")
    lines.extend(["", "## Remaining gaps", ""] + [f"- {gap}" for gap in inventory["remaining_gaps"]])
    lines.extend(["", "## Optional source choice", "", inventory["optional_sources"], ""])
    (out / "raw_data_inventory.md").write_text("\n".join(lines), encoding="utf-8")
    # Show a short summary in the terminal when the checks finish.
    print(json.dumps({"checked_responses": len(entries), "matching_fingerprints": inventory["original_responses_with_matching_fingerprints"],
                      "validation_counts": statuses, "nasa_nonmissing_counts": checks.get("nasa_power", {}).get("nonmissing_records_per_parameter"),
                      "osm_counts": checks.get("osm", {}).get("counts"), "osm_tag_counts": checks.get("osm", {}).get("tag_counts"),
                      "current_holder_entries": checks.get("bhunaksha_current_holder_entries")}, indent=2))


# Start the work below only when this file is run directly.
# Importing a helper from this file does not start the whole collection job.
if __name__ == "__main__":
    main()
