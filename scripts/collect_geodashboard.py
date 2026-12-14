# BEGINNER READING NOTES
# Uses the shared downloader to save the official village/admin report and receipt.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Save the assignment's official village-verification report without changing it.

Uses only Python's standard library. A separate metadata file records the URL,
retrieval time, and SHA-256 fingerprint. Existing captures are never overwritten.
"""

# These are tools already included with Python: terminal options, JSON, files, dates, downloads, and fingerprints.
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


# Ask the exact official report supplied by the assignment: Meerut 138, Sardhana 00732.
SOURCE_URL = (
    "https://upbhulekh.gov.in/GeoDashboard/public_report"
    "?distCode=138&tehsilCode=00732"
)


# This is the script's main set of instructions.
# Easy explanation: Download the official report, check expected village information, and save
# the source receipt and collection details.
def main():
    # Read an optional --project-root address. Normally the script finds the project itself.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project-root", type=Path, default=Path(__file__).resolve().parents[1]
    )
    args = parser.parse_args()
    # Work out the full project address and choose its raw-report folder.
    root = args.project_root.resolve()
    folder = root / "data" / "raw" / "geodashboard"
    # Create the folder if it is missing; do not complain if it already exists.
    folder.mkdir(parents=True, exist_ok=True)
    # Remember the request time and make a unique timestamp for the filename.
    requested_at = datetime.now(timezone.utc)
    stamp = requested_at.strftime("%Y%m%dT%H%M%S%fZ")
    # The webpage and its JSON receipt will be separate files.
    capture = folder / f"sardhana_00732_{stamp}.html"
    metadata_path = capture.with_suffix(".metadata.json")
    # Start the download receipt with the source address and request time.
    metadata = {
        "source": "UP GeoDashboard",
        "source_url": SOURCE_URL,
        "requested_at_utc": requested_at.isoformat(),
        "metadata_kind": "Project-created acquisition metadata",
    }
    # Prepare a read-only webpage request. User-Agent is our project's label.
    request = Request(SOURCE_URL, headers={"User-Agent": "HeuroStudyProject/0.1"})
    # Attempt the request and record its real outcome.
    try:
        # Open the connection. with closes it when we finish.
        with urlopen(request, timeout=30) as response:
            # Keep the original reply bytes, just as the website sent them.
            body = response.read()
            metadata.update(
                http_status=response.status,
                final_url=response.geturl(),
                content_type=response.headers.get("Content-Type"),
                retrieved_at_utc=datetime.now(timezone.utc).isoformat(),
            )
        # x refuses to overwrite an earlier file; b writes unchanged bytes.
        with capture.open("xb") as output:
            output.write(body)
        # Add the saved filename, size, and fingerprint to the receipt.
        metadata.update(
            status="downloaded",
            file=capture.relative_to(root).as_posix(),
            bytes=len(body),
            sha256=hashlib.sha256(body).hexdigest(),
            # Finding 118661 is only a quick clue. The complete village row must also be checked.
            contains_target_code=b"118661" in body,
            note="Code presence alone is not verification; inspect its complete table row.",
        )
    # If collection fails, save the reason and stop. Never create made-up replacement data.
    except (HTTPError, URLError, TimeoutError, OSError) as error:
        metadata.update(status="failed", error=str(error))
        with metadata_path.open("x", encoding="utf-8") as output:
            json.dump(metadata, output, ensure_ascii=False, indent=2)
            output.write("\n")
        raise SystemExit(f"Acquisition failed; details saved in {metadata_path}: {error}")
    # Write the receipt. Keeping it separate preserves the original webpage.
    with metadata_path.open("x", encoding="utf-8") as output:
        json.dump(metadata, output, ensure_ascii=False, indent=2)
        output.write("\n")
    # Show the receipt in the terminal so we can see what happened.
    print(json.dumps(metadata, ensure_ascii=False, indent=2))


# Start the work below only when this file is run directly.
# Importing a helper from this file does not start the whole collection job.
if __name__ == "__main__":
    main()
