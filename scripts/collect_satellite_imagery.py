# BEGINNER READING NOTES
# Requests dated GIBS browse pictures and supporting legends/catalogues/metadata; records
# request parameters. It does not calculate exact parcel NDVI.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Collect NASA GIBS imagery and supporting product metadata.

The PNGs are rendered satellite browse images, not scientific NDVI arrays.
No scalar parcel NDVI or land-cover class is inferred from their colours.
"""

# Built-in tools handle terminal options, XML catalogues, downloads, dates, and files.
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
from pathlib import Path
from urllib.parse import urlencode
import xml.etree.ElementTree as ET

# Reuse our download helper and NASA's image-service address.
from collect_raw_sources import capture, GIBS_BASE


# Choose advertised satellite layers, download their pictures and keys, and record the checks.
# Easy explanation: Request dated satellite browse images and supporting information, preserve
# responses and receipts, and save a collection report.
def main():
    # These options let the person running the script choose the project folder and image dates.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--date", default="2026-10-15")
    parser.add_argument("--reference-date", default="2026-10-01")
    args = parser.parse_args()
    # Check that both dates are written as year-month-day.
    datetime.strptime(args.date, "%Y-%m-%d")
    datetime.strptime(args.reference_date, "%Y-%m-%d")
    root = args.project_root.resolve()
    # Look for the image menu saved by collect_raw_sources.py.
    capabilities = sorted((root / "data/raw/gibs").glob("wms_capabilities_*.xml"))
    # We need the menu first so we can use actual advertised layer names.
    if not capabilities:
        raise SystemExit("First run collect_raw_sources.py --only gibs to save the layer catalogue.")
    # Read the most recent menu. This XML is structured text describing image choices.
    doc = ET.parse(capabilities[-1])
    # These short names help find XML tags belonging to the WMS service and its links.
    ns = {"w": "http://www.opengis.net/wms", "x": "http://www.w3.org/1999/xlink"}
    # Make a lookup: each image-layer name points to its description in the menu.
    layer_nodes = {n.findtext("w:Name", namespaces=ns): n for n in doc.findall(".//w:Layer", ns)}
    # True colour is a normal-looking view; NDVI is a coloured view of vegetation-index ranges.
    layers = ["MODIS_Terra_CorrectedReflectance_TrueColor", "MODIS_Terra_NDVI_8Day"]
    # Also save NASA's tile catalogue, which contains useful layer details and colour-map links.
    specs = [("wmts_capabilities", "xml", "https://gibs.earthdata.nasa.gov/wmts/epsg4326/best/1.0.0/WMTSCapabilities.xml",
              {"purpose": "Original satellite layer descriptions, tile resolution, dates, and metadata links"})]
    metadata_links = []
    # Prepare the requests for each chosen image type.
    for layer in layers:
        # Stop if NASA's saved menu does not list this layer. Do not guess a replacement.
        if layer not in layer_nodes:
            raise SystemExit(f"Layer not advertised by saved capabilities: {layer}")
        node = layer_nodes[layer]
        # Our image order: layer, date, geographic rectangle, and picture size.
        # BBOX is west,south,east,north here. 512 pixels does not mean a 512-pixel sensor measured this field.
        params = {
            "SERVICE": "WMS", "VERSION": "1.1.1", "REQUEST": "GetMap",
            "LAYERS": layer, "STYLES": "", "SRS": "EPSG:4326",
            "BBOX": "77.6662,29.0878,77.7662,29.1878",
            "WIDTH": 512, "HEIGHT": 512, "FORMAT": "image/png",
            "TRANSPARENT": "TRUE", "TIME": args.date,
        }
        # Put the request choices and scientific limits in the image's receipt.
        context = {
            "layer": layer, "requested_date": args.date,
            "bbox": [77.6662, 29.0878, 77.7662, 29.1878],
            "bbox_order": "west,south,east,north (WMS 1.1.1 EPSG:4326)",
            "coordinate_scope": "Window around assignment village reference point; not parcel geometry",
            "image_kind": "Rendered GIBS browse imagery, not a scientific measurement raster",
            "pixel_dimensions_are_not_native_sensor_resolution": True,
            "ndvi_scalar": None,
            "advertised_time_dimension": [{**d.attrib, "values": d.text} for d in node.findall("w:Dimension", ns)],
        }
        # Add the full image request to the download list.
        specs.append((f"{layer}_{args.date}", "png", GIBS_BASE + "?" + urlencode(params), context))
        # Save a second date for the true-colour view because visibility can differ between dates.
        if layer == layers[0] and args.reference_date != args.date:
            reference_params = {**params, "TIME": args.reference_date}
            reference_context = {**context, "requested_date": args.reference_date,
                                 "purpose": "Second dated true-colour reference; cloud and image quality may vary"}
            specs.append((f"{layer}_{args.reference_date}", "png", GIBS_BASE + "?" + urlencode(reference_params), reference_context))
        # Keep a record of the advertised product-description links. Earlier replies were wrong content.
        resource = node.find("w:MetadataURL/w:OnlineResource", ns)
        if resource is not None:
            url = resource.get("{http://www.w3.org/1999/xlink}href")
            metadata_links.append({"layer": layer, "url": url,
                                   "note": "Initial retrieval returned an HTML directory listing, not product metadata. Retained as failed-content evidence; use WMTS catalogue instead."})
        # A legend is a picture explaining the colours. Use the link NASA advertises.
        legend = node.find("w:Style/w:LegendURL/w:OnlineResource", ns)
        if legend is not None:
            url = legend.get("{http://www.w3.org/1999/xlink}href")
            specs.append((f"{layer}_legend", "png", url, {"layer": layer, "purpose": "Original browse-image legend; not a parcel measurement"}))
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    results = []
    wmts_body = None
    # Download up to three independent items at a time.
    with ThreadPoolExecutor(max_workers=3) as executor:
        pending = {executor.submit(capture, root, run_id, "gibs", *spec): spec for spec in specs}
        for future in as_completed(pending):
            spec = pending[future]
            metadata, body = future.result()
            if spec[0] == "wmts_capabilities" and metadata["status"] == "downloaded":
                wmts_body = body
            # A successful connection is only the first check. Inspect the kind of content received too.
            valid = metadata["status"] == "downloaded"
            if valid and spec[1] == "png":
                # PNG pictures begin with these specific bytes. This checks format, not scientific accuracy.
                valid = body.startswith(b"\x89PNG\r\n\x1a\n")
            elif valid and spec[1] == "xml":
                try:
                    xml_root = ET.fromstring(body)
                    valid = "Exception" not in xml_root.tag
                except ET.ParseError:
                    valid = False
            results.append({"acquisition": metadata, "valid_format": valid})
    # Read the downloaded tile menu to find NASA's actual colour-map link.
    if wmts_body:
        wmts_doc = ET.fromstring(wmts_body)
        wmts_ns = {"w": "http://www.opengis.net/wmts/1.0", "o": "http://www.opengis.net/ows/1.1"}
        for layer in wmts_doc.findall(".//w:Layer", wmts_ns):
            # We want the colour key for the vegetation layer, not an unrelated image.
            if layer.findtext("o:Identifier", namespaces=wmts_ns) == "MODIS_Terra_NDVI_8Day":
                for item in layer.findall("o:Metadata", wmts_ns):
                    # Version 1.3 maps image colours to NDVI ranges. It is not an exact parcel measurement.
                    if item.get("{http://www.w3.org/1999/xlink}role", "").endswith("colormap/1.3"):
                        url = item.get("{http://www.w3.org/1999/xlink}href")
                        metadata, body = capture(root, run_id, "gibs", "NDVI_colormap_v1_3", "xml", url,
                            {"purpose": "Original colour-to-NDVI-range mapping advertised in WMTS catalogue; not a scalar parcel measurement"})
                        valid = False
                        if metadata["status"] == "downloaded":
                            try:
                                valid = "ColorMap" in ET.fromstring(body).tag
                            except ET.ParseError:
                                pass
                        results.append({"acquisition": metadata, "valid_format": valid})
                        break
    # Save a readable-by-programs report of the downloads and format checks.
    report = root / "outputs" / f"satellite_acquisition_{run_id}.json"
    report.write_text(json.dumps({"results": results, "wms_metadata_links": metadata_links}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Satellite report: {report}")
    print("Format checks:", [(r["acquisition"].get("file"), r["valid_format"]) for r in results])


# Start the work below only when this file is run directly.
# Importing a helper from this file does not start the whole collection job.
if __name__ == "__main__":
    main()
