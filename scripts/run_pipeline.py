# BEGINNER READING NOTES
# Coordinator: verifies raw fingerprints, normalizes, loads the database, builds graph, and
# generates answers. Uses saved evidence rather than recollecting online.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""One command: unchanged evidence -> clean tables -> database -> graph -> answers."""

import argparse
from datetime import datetime, timezone
import time

import normalize
import build_graph
import answer_questions
from database import load_database
from project import ROOT, dump_json, load_json, sha256


# Easy explanation: Coordinate the saved-data workflow: verify fingerprints, normalize, load the
# database, build the graph and query answers.
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=["postgres", "sqlite"], default="postgres")
    args = parser.parse_args()
    started = time.perf_counter()
    # Check originals first. This does not redownload anything or edit the evidence.
    checked = 0
    for receipt in (ROOT / "data/raw").rglob("*.metadata.json"):
        meta = load_json(receipt)
        if meta.get("file"):
            if sha256(ROOT / meta["file"]) != meta["sha256"]: raise ValueError("Raw evidence fingerprint mismatch")
            checked += 1
    print(f"[1/5] {checked} original source responses verified")
    tables = normalize.main()
    print("[2/5] Clean canonical tables and field provenance written")
    load_database(args.backend)
    print(f"[3/5] Loaded {args.backend} with constraints and no duplicate records")
    graph = build_graph.main(args.backend)
    print("[4/5] Ontology and actual database graph exported")
    answers = answer_questions.main(args.backend)
    print("[5/5] All six question outputs generated from queries")
    report = {"status": "passed", "backend": args.backend, "finished_at_utc": datetime.now(timezone.utc).isoformat(),
        "elapsed_seconds": round(time.perf_counter()-started, 3), "verified_raw_responses": checked,
        "canonical_sha256": sha256(ROOT / "data/processed/canonical_data.json"),
        "table_counts": {name: len(rows) for name, rows in tables.items()}, "graph": graph,
        "questions_generated": 6, "limitations": answers["limits"]}
    dump_json(ROOT / "outputs/run_report.json", report)
    dump_json(ROOT / f"outputs/run_report_{args.backend}.json", report)
    print(f"Finished successfully in {report['elapsed_seconds']} seconds. See outputs/answers.md.")


if __name__ == "__main__":
    main()
