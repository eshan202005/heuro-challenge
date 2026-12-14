# BEGINNER READING NOTES
# Sends read-only HTTP requests for NASA POWER, OSM, and the GIBS catalogue. Its reusable
# capture() saves original bytes and a separate receipt, including failure responses.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Collect original NASA POWER, OpenStreetMap, and NASA GIBS responses.

Run from the project root with: python scripts/collect_raw_sources.py
Only Python's standard library is required. Raw responses are never edited.
"""

# Lines starting with # are explanations for you; Python does not run them.
# These imports bring in Python's built-in tools. No extra package install is needed.
# argparse reads options typed after a script name, such as --only nasa_power.
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET


# This is NASA's internet address plus our order: location, October dates, and three measurements.
POWER_URL = (
    "https://power.larc.nasa.gov/api/temporal/daily/point?"
    "parameters=T2M,PRECTOTCORR,ALLSKY_SFC_SW_DWN&community=AG&"
    "longitude=77.7162&latitude=29.1378&start=20261001&end=20261031&format=JSON"
)
# The map search rectangle is written as west, south, east, north. It surrounds the village.
OSM_BBOX = "77.6762,29.0978,77.7562,29.1778"
# This is NASA's image service. Later we add the image type, date, and map rectangle.
GIBS_BASE = "https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi"


# A small reusable helper: give us the current time using the common UTC time standard.
# Easy explanation: Return the current UTC timestamp so collection receipts use a common time
# standard.
def utc_now():
    return datetime.now(timezone.utc).isoformat()


# Main reusable downloader. Other scripts call this function instead of copying its code.
# Inputs describe the website request and where to save it. Outputs are a receipt and the received bytes.
# Easy explanation: Send the described web request, save original reply bytes without cleaning
# them, and write a separate receipt; preserve error replies too.
def capture(root, run_id, source, name, extension, url, context=None,
            method="GET", request_body=None, request_content_type=None):
    """Save response bytes plus a separate project-created acquisition receipt."""
    # Build the source's folder address, for example data/raw/nasa_power.
    folder = root / "data" / "raw" / source
    # Make missing folders. It is fine if they already exist.
    folder.mkdir(parents=True, exist_ok=True)
    # Add this run's timestamp to the filename so separate downloads stay separate.
    path = folder / f"{name}_{run_id}.{extension}"
    # Put a download receipt beside the original file.
    meta_path = path.with_suffix(".metadata.json")
    # A dictionary stores labelled facts. This one describes the download, not the climate or map itself.
    metadata = {
        "metadata_kind": "Project-created acquisition metadata, not an original response",
        "source": source,
        "source_url": url,
        "requested_at_utc": utc_now(),
        "context": context or {},
        "request_method": method,
    }
    # body will hold the original reply. None means no reply has been received yet.
    body = None
    # Headers are labels sent with our request. User-Agent identifies this small project.
    headers = {"User-Agent": "HeuroStudyProject/0.1"}
    # Some services need to know whether we are sending JSON or form-style search fields.
    if request_content_type:
        headers["Content-Type"] = request_content_type
    # If we send search fields, also keep their text in the receipt so the request can be repeated.
    if request_body is not None:
        metadata["request_body_utf8"] = request_body.decode("utf-8")
    # Prepare the request. GET puts search choices in the URL; POST can send them in a request body.
    request = Request(url, headers=headers, data=request_body, method=method)
    # Try the internet request. The timeout limits blocking network operations; it is not a full-job timer.
    try:
        with urlopen(request, timeout=45) as response:
            # Read the returned bytes exactly as supplied; do not clean or convert the raw reply.
            body = response.read()
            metadata.update(
                status="downloaded", http_status=response.status,
                content_type=response.headers.get("Content-Type"),
                final_url=response.geturl(),
                response_date=response.headers.get("Date"),
                retrieved_at_utc=utc_now(),
            )
    # A website can reject a request. Keep its original error message as evidence.
    except HTTPError as error:
        body = error.read()
        metadata.update(status="failed", http_status=error.code, error=str(error), retrieved_at_utc=utc_now())
        path = path.with_suffix(".error-body")
    # If connection or file operations fail, record the problem instead of inventing data.
    except (URLError, TimeoutError, OSError) as error:
        metadata.update(status="failed", error=str(error), retrieved_at_utc=utc_now())
    # Save whatever reply arrived, including an error reply when there is one.
    if body is not None:
        # x means create a NEW file, refusing to overwrite; b means preserve the exact bytes.
        with path.open("xb") as output:
            output.write(body)
        # Count the bytes and calculate a SHA-256 fingerprint to check the saved file later.
        metadata.update(file=path.relative_to(root).as_posix(), bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    # Save our separate receipt as readable JSON. UTF-8 also keeps Hindi text readable.
    with meta_path.open("x", encoding="utf-8") as output:
        json.dump(metadata, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(f"{source}/{name}: {metadata['status']} ({metadata.get('bytes', 0)} bytes)", flush=True)
    # Hand both the receipt and original reply back to the script that asked for the download.
    return metadata, body


# Check whether NASA returned the requested parameters and all requested October dates.
# Easy explanation: Check the NASA reply has the requested parameters and October dates instead
# of accepting any successful HTTP reply.
def validate_power(metadata, body):
    if metadata["status"] != "downloaded":
        return {"valid": False, "reason": metadata.get("error")}
    try:
        # Turn JSON text into Python's labelled objects so we can inspect it.
        data = json.loads(body)
        parameters = data["properties"]["parameter"]
        # Build the date labels 20261001 through 20261031. range stops before 32.
        expected = {f"202610{day:02d}" for day in range(1, 32)}
        counts = {name: len(parameters[name]) for name in ("T2M", "PRECTOTCORR", "ALLSKY_SFC_SW_DWN")}
        # Every requested measurement should contain exactly those dates, not just any 31 entries.
        dates_match = all(set(parameters[name]) == expected for name in counts)
        return {
            "valid": dates_match,
            "dates_match_requested_october": dates_match,
            "records_per_parameter": counts,
            "parameter_metadata": data.get("parameters"),
            "response_header": data.get("header"),
            "returned_geometry": data.get("geometry"),
            "scope": "Assignment village reference coordinate; not a parcel sensor measurement",
        }
    except (ValueError, KeyError, TypeError) as error:
        return {"valid": False, "reason": str(error)}


# Read the OpenStreetMap reply and summarize its contents without modifying it.
# Easy explanation: Check that the saved OSM response is map XML with expected object types and
# report its contents.
def validate_osm(metadata, body):
    if metadata["status"] != "downloaded":
        return {"valid": False, "reason": metadata.get("error")}
    try:
        # XML is structured text with tags. ElementTree reads those tags.
        doc = ET.fromstring(body)
        if doc.tag != "osm":
            return {"valid": False, "reason": "Response root is not osm"}
        # Nodes are map points; ways connect points; relations group related map objects.
        counts = {kind: len(doc.findall(kind)) for kind in ("node", "way", "relation")}
        categories = {"highway": 0, "railway": 0, "waterway": 0}
        examples = []
        # Look through the map objects. Their tags describe things such as roads, rail, and canals.
        for element in doc:
            tags = {tag.attrib["k"]: tag.attrib["v"] for tag in element.findall("tag")}
            for category in categories:
                if category in tags:
                    categories[category] += 1
            if tags.get("railway") == "station" or tags.get("waterway") == "canal" or tags.get("ref"):
                if len(examples) < 30:
                    examples.append({"type": element.tag, "id": element.get("id"), "tags": tags})
        # These counts describe tagged map objects, not a cleaned list of unique roads or stations.
        return {"valid": counts["node"] > 0, "counts": counts, "tag_counts": categories, "tag_examples": examples,
                "bbox_order": "west,south,east,north", "bbox": OSM_BBOX,
                "scope": "Village-centred search window, not a cadastral parcel boundary",
                "attribution": "OpenStreetMap contributors", "license_url": "https://www.openstreetmap.org/copyright"}
    except (ET.ParseError, KeyError) as error:
        return {"valid": False, "reason": str(error)}


# Coordinate this script's downloads and save a report of the results.
# Easy explanation: Read command options, collect the requested NASA/OSM/GIBS responses,
# validate them and save a collection-run report.
def main():
    # Read optional choices typed in the terminal. Defaults collect NASA POWER, OSM, and GIBS.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--only", nargs="+", choices=["nasa_power", "osm", "gibs"], default=["nasa_power", "osm", "gibs"])
    args = parser.parse_args()
    # Find the project folder even if the terminal started somewhere else.
    root = args.project_root.resolve()
    # Give this collection run its own time-based label. Z means UTC.
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    # This is the shopping list: filename, file type, website address, and useful notes for each source.
    specs = {
        "nasa_power": ("mataur_daily_20261001_20261031", "json", POWER_URL,
                       {"latitude": 29.1378, "longitude": 77.7162, "coordinate_scope": "assignment village reference point"}),
        "osm": ("mataur_surroundings", "osm", "https://api.openstreetmap.org/api/0.6/map?" + urlencode({"bbox": OSM_BBOX}),
                {"bbox": OSM_BBOX, "bbox_order": "west,south,east,north", "license": "ODbL", "attribution": "OpenStreetMap contributors"}),
        "gibs": ("wms_capabilities", "xml", GIBS_BASE + "?" + urlencode({"SERVICE": "WMS", "REQUEST": "GetCapabilities", "VERSION": "1.3.0"}),
                 {"purpose": "Discover available imagery layers, dates, and supported formats before requesting data"}),
    }
    results = {}
    # Up to three independent downloads can wait for the internet at the same time.
    with ThreadPoolExecutor(max_workers=3) as executor:
        pending = {executor.submit(capture, root, run_id, source, *specs[source]): source for source in args.only}
        # Handle each download when it finishes; it does not have to finish in list order.
        for future in as_completed(pending):
            source = pending[future]
            metadata, body = future.result()
            result = {"acquisition": metadata}
            # Run the check that fits this particular source.
            if source == "nasa_power":
                result["validation"] = validate_power(metadata, body)
            elif source == "osm":
                result["validation"] = validate_osm(metadata, body)
            elif metadata["status"] == "downloaded":
                try:
                    doc = ET.fromstring(body)
                    # XML namespaces label groups of tags. This short nickname helps us find NASA's WMS tags.
                    ns = {"wms": "http://www.opengis.net/wms"}
                    selected = []
                    for layer in doc.findall(".//wms:Layer", ns):
                        name = layer.findtext("wms:Name", namespaces=ns)
                        if name in ("MODIS_Terra_CorrectedReflectance_TrueColor", "MODIS_Terra_NDVI_8Day", "MODIS_Terra_Land_Cover_Type_1"):
                            selected.append({"name": name, "title": layer.findtext("wms:Title", namespaces=ns),
                                             "abstract": layer.findtext("wms:Abstract", namespaces=ns),
                                             "dimensions": [{**d.attrib, "values": d.text} for d in layer.findall("wms:Dimension", ns)]})
                    formats = [n.text for n in doc.findall(".//wms:GetMap/wms:Format", ns)]
                    result["validation"] = {"valid": bool(selected), "selected_layers": selected, "getmap_formats": formats}
                except ET.ParseError as error:
                    result["validation"] = {"valid": False, "reason": str(error)}
            results[source] = result
    # Save a project-created report separately from the original source replies.
    output_dir = root / "outputs"
    output_dir.mkdir(exist_ok=True)
    report = output_dir / f"raw_acquisition_{run_id}.json"
    with report.open("x", encoding="utf-8") as output:
        json.dump({"run_id": run_id, "sources": results}, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(f"Validation report: {report}", flush=True)
    for source, result in results.items():
        print(source + " validation: " + json.dumps(result.get("validation", {}), ensure_ascii=False), flush=True)


# Start the work below only when this file is run directly.
# Importing a helper from this file does not start the whole collection job.
if __name__ == "__main__":
    main()
