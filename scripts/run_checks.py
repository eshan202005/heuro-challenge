# BEGINNER READING NOTES
# Runs the unittest suite for the selected backend, captures detailed output, and writes
# validation JSON/log.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Run the project checks and keep both readable and machine-readable results."""

import argparse
from datetime import datetime, timezone
import io
import os
import unittest
from project import ROOT, dump_json


# Easy explanation: Run the selected backend test suite and save both the detailed log and a
# machine-readable pass/fail summary.
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend",choices=["postgres","sqlite"],default="postgres")
    args=parser.parse_args()
    os.environ["HEURO_TEST_BACKEND"]=args.backend
    suite=unittest.defaultTestLoader.discover(str(ROOT/"tests"))
    stream=io.StringIO()
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    text=stream.getvalue()
    (ROOT/"outputs/validation.log").write_text(text,encoding="utf-8")
    dump_json(ROOT/"outputs/validation.json",{"checked_at_utc":datetime.now(timezone.utc).isoformat(),"backend":args.backend,
        "tests_run":result.testsRun,"passed":result.wasSuccessful(),"failures":len(result.failures),"errors":len(result.errors),"skipped":len(result.skipped)})
    print(text)
    if not result.wasSuccessful():raise SystemExit(1)


if __name__=="__main__":main()
