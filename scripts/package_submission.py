# BEGINNER READING NOTES
# Selects submission files, excludes local secrets/environments/caches, writes the ZIP and
# manifest, and verifies archived file bytes.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Create a portable submission archive while excluding local secrets and caches."""

from datetime import datetime, timezone
import hashlib
from pathlib import Path
import zipfile

from database import environment
from project import ROOT, dump_json, sha256


# Easy explanation: Decide whether a file belongs in the submission; exclude secrets,
# environments, caches, Git internals and local database snapshots.
def included(path):
    relative=path.relative_to(ROOT)
    if any(part in {".git",".venv",".browser-cache","__pycache__","submission"} for part in relative.parts):return False
    if path.name.startswith(".env") and path.name!=".env.example":return False
    if path.suffix in {".pyc",".sqlite"} or ".sqlite-" in path.name:return False
    return True


# Easy explanation: List permitted submission files, create their fingerprint manifest, build
# the ZIP, and verify every archived member.
def main():
    manifest=ROOT/"docs/SUBMISSION_MANIFEST.json"
    files=sorted(p for p in ROOT.rglob("*") if p.is_file() and included(p) and p!=manifest)
    password=environment().get("POSTGRES_PASSWORD","").encode()
    entries=[]
    for path in files:
        body=path.read_bytes()
        if password and password in body:raise ValueError("Local password found in a would-be archive file")
        entries.append({"file":path.relative_to(ROOT).as_posix(),"bytes":len(body),"sha256":hashlib.sha256(body).hexdigest()})
    dump_json(manifest,{"generated_at_utc":datetime.now(timezone.utc).isoformat(),"files":entries,
        "note":"This manifest excludes its own hash to avoid a circular fingerprint. It is included in the archive.",
        "excluded":"Local .env, virtual environment, browser/Python caches, SQLite snapshot, Git internals, and archive directory."})
    files.append(manifest)
    output=ROOT/"submission/heuro-submission.zip";output.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for path in files:archive.write(path,"heuro-submission/"+path.relative_to(ROOT).as_posix())
    # Read back every archived file and compare it with the current project bytes.
    with zipfile.ZipFile(output) as archive:
        bad=archive.testzip()
        if bad:raise ValueError("Archive CRC check failed: "+bad)
        for path in files:
            archived=archive.read("heuro-submission/"+path.relative_to(ROOT).as_posix())
            if hashlib.sha256(archived).hexdigest()!=sha256(path):raise ValueError("Archive file differs: "+str(path))
    dump_json(ROOT/"submission/archive_receipt.json",{"file":output.name,"files":len(files),"bytes":output.stat().st_size,"sha256":sha256(output),"all_members_verified":True,"local_password_excluded":True})
    print(f"Submission archive: {output}; {len(files)} files; {output.stat().st_size} bytes. All members verified; local password excluded.")


if __name__=="__main__":main()
