# BEGINNER READING NOTES
# Requests readable plot details, map report, bounds, and coordinate-system information.
# Decodes the Base64 map picture and preserves the exact-vector authorization rejection.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Retry public BhuNaksha data services using the actual selected plot number.

Endpoint names and request formats were read from the public portal client
referenced by its homepage. These are read-only requests; no login is attempted.
"""

# Built-in helpers let us download, read JSON, manage files, and decode an image.
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import base64
import hashlib
import json
from pathlib import Path
from urllib.parse import urlencode

# Reuse the downloader we already wrote. It also creates receipts and preserves failures.
from collect_raw_sources import capture


# Ask for extra boundary information and the map's coordinate reference after we have a plot ID.
# Easy explanation: Request exact vector geometry and coordinate-system evidence; preserve an
# authorization rejection instead of inventing a shape.
def collect_geometry_details(root, run, lookup):
    # Official service address used by BhuNaksha's published public client.
    base = "https://upbhunaksha.gov.in/bhunakshaserver"
    # This combined code identifies district 138, tehsil 00732, and village 118661.
    giscode = "13800732118661"
    # The earlier plot lookup supplies the service's internal plot ID.
    plot_id = lookup.get("id")
    # Stop if the lookup did not identify a plot; guessing an ID would be unreliable.
    if not plot_id:
        raise ValueError("The original lookup did not return a plot ID")
    # Prepare two read-only requests: exact geometry, and the map's coordinate system/bounds.
    # The exact-vector request previously returned 401: authorization is required. We preserve that refusal.
    specs = [
        ("parcel_798_geometry", "json", base + "/v1/khasramap/plot?" + urlencode({"bhucode": giscode, "id": plot_id}),
         {"giscode": giscode, "plot_no": "798", "plot_id": plot_id, "purpose": "Original parcel geometry response"},
         "POST", b"{}", "application/json"),
        ("mataur_map_reference", "json", base + "/MapInfo/getVVVVExtentGeoref",
         {"purpose": "Original map CRS and extent; district, tehsil, village selected as in public portal"},
         "POST", urlencode({"gisLevels": "138,00732,118661"}).encode(), "application/x-www-form-urlencoded"),
    ]
    results = []
    # These two requests are independent, so let them wait for their replies together.
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [executor.submit(capture, root, run, "bhunaksha", *spec) for spec in specs]
        for future in as_completed(futures):
            metadata, body = future.result()
            results.append(metadata)
            if body:
                doc = json.loads(body)
                print("Geometry/reference response:", json.dumps(doc, ensure_ascii=False)[:6500], flush=True)
    return results


# The map report packages an image as Base64 text. Convert that package back into an ordinary image file.
# Easy explanation: Decode the source imageBase64 text into a viewable PNG and save its receipt.
# Decoding does not read text or extract a boundary.
def decode_map_preview(root, response_file, response):
    # Look for the text field containing the map picture.
    encoded = response.get("imageBase64")
    # If there is no picture, there is nothing to turn into a preview.
    if not encoded:
        return None
    # Some images start with a label such as data:image/png;base64,. Remove only that wrapper.
    if encoded.startswith("data:"):
        encoded = encoded.split(",", 1)[1]
    # Decode the packaging. This does not draw, enhance, or change the map.
    image = base64.b64decode(encoded, validate=True)
    # Read the image's opening bytes to choose a suitable filename ending.
    extension = "png" if image.startswith(b"\x89PNG") else "jpg" if image.startswith(b"\xff\xd8") else "bin"
    # Keep the viewable picture in previews. The original reply stays in data/raw.
    folder = root / "outputs" / "previews"
    folder.mkdir(exist_ok=True)
    name = Path(response_file).stem
    path = folder / f"{name}.{extension}"
    # Save a new preview, preserving its decoded image bytes.
    with path.open("xb") as output:
        output.write(image)
    # This receipt links the preview to its original JSON and records its fingerprint.
    metadata = {
        "file": path.relative_to(root).as_posix(),
        "representation": "Unchanged decoded imageBase64 field from original BhuNaksha JSON response",
        "parent_response": response_file,
        "sha256": hashlib.sha256(image).hexdigest(),
        "reported_scale": response.get("scale"),
        "decoded_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    path.with_suffix(".metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return metadata


# Collect the selected parcel's public lookup, text details, and map image, then check extra map information.
# Easy explanation: Request plot information and map evidence for the selected parcel, save
# results, decode the map preview and record geometry limits.
def main():
    # Find this project's folder from the script's own location.
    root = Path(__file__).resolve().parents[1]
    # Official service address used by BhuNaksha's published public client.
    base = "https://upbhunaksha.gov.in/bhunakshaserver"
    # The study is deliberately small: Mataur village and plot 798.
    giscode, plot = "13800732118661", "798"
    run = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    # Notes explaining which parcel we requested and how these public addresses were identified.
    context = {
        "giscode": giscode, "plot_no": plot,
        "endpoint_discovery": "Official public homepage -> main-ZO5QKLE3.js -> public map service methods",
        "purpose": "Collect parcel evidence and retry the earlier frontend report with actual plot 798 instead of undefined",
    }
    # First obtain the plot's enclosing rectangle/ID, readable record, and public map report.
    specs = [
        ("parcel_798_geometry_lookup", "json", base + "/MapInfo/getPlotByPlotNo", context,
         "POST", urlencode({"giscode": giscode, "plotno": plot}).encode(), "application/x-www-form-urlencoded"),
        ("parcel_798_plot_info", "html", base + "/MapInfo/getPlotInfo", context,
         "POST", json.dumps({"gisCode": giscode, "plotNo": plot}).encode(), "application/json"),
        ("parcel_798_map_report", "json", base + "/api/plots?" + urlencode({"gisCode": giscode, "plotNo": plot, "type": "D"}), context),
    ]
    results = []
    lookup_doc = None
    # Request the three independent public replies together.
    with ThreadPoolExecutor(max_workers=3) as executor:
        pending = {executor.submit(capture, root, run, "bhunaksha", *spec): spec[0] for spec in specs}
        for future in as_completed(pending):
            name = pending[future]
            metadata, body = future.result()
            summary = {"acquisition": metadata}
            if body:
                try:
                    # If the reply is JSON, read its labelled values.
                    doc = json.loads(body)
                    # Keep the internal plot ID for the later exact-geometry request.
                    if name == "parcel_798_geometry_lookup":
                        lookup_doc = doc
                    # A successful report can supply the image used for our preview.
                    elif name == "parcel_798_map_report":
                        summary["decoded_map"] = decode_map_preview(root, metadata["file"], doc)
                    summary["response_type"] = type(doc).__name__
                    if isinstance(doc, dict):
                        summary["top_level_fields"] = list(doc)
                        summary["short_values"] = {k: v for k, v in doc.items() if v is None or isinstance(v, (int, float, bool)) or isinstance(v, str) and len(v) < 200}
                    else:
                        summary["response_preview"] = str(doc)[:500]
                # The holder-details reply is readable text rather than JSON; keep it as text.
                except (ValueError, UnicodeDecodeError):
                    summary["response_type"] = "text"
                    summary["response_preview"] = body.decode("utf-8", errors="replace")[:200]
            results.append(summary)
            print(name, json.dumps({k: v for k, v in summary.items() if k != "acquisition"}, ensure_ascii=False), flush=True)
    # Ask the additional questions only if the first lookup identified the plot.
    details = collect_geometry_details(root, run, lookup_doc) if lookup_doc else []
    # Save a summary of this run, separate from the source replies themselves.
    report = root / "outputs" / f"bhunaksha_retry_{run}.json"
    report.write_text(json.dumps({"results": results, "geometry_details": details}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Retry report: {report}")


# Start the work below only when this file is run directly.
# Importing a helper from this file does not start the whole collection job.
if __name__ == "__main__":
    main()
