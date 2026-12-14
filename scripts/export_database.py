# BEGINNER READING NOTES
# Exports the project database as SQL and can verify restoration into a fresh temporary
# database.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Export the project schema/data and optionally prove it restores into an empty database."""

import argparse
import json
import subprocess
import uuid
from project import ROOT, dump_json, sha256
from database import environment


# Easy explanation: Run a command inside this project database container and return its output.
# Arguments are passed separately to avoid shell quoting problems.
def docker(*args, input_bytes=None):
    # Argument lists avoid shell quoting problems and never print the password.
    result=subprocess.run(["docker","compose","-p","heuro-task","exec","-T","db",*args],cwd=ROOT,
                          input=input_bytes,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
    return result.stdout


# Easy explanation: Export the project database as SQL; optionally restore it into a fresh
# temporary database and verify expected counts.
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-restore",action="store_true")
    args=parser.parse_args()
    env=environment();user=env.get("POSTGRES_USER","heuro");database=env.get("POSTGRES_DB","heuro")
    body=docker("pg_dump","-U",user,"--no-owner","--no-privileges","--schema=heuro",database)
    body=b"-- Project dump. Restore into an EMPTY PostgreSQL database.\nCREATE EXTENSION IF NOT EXISTS postgis;\n"+body
    password=env.get("POSTGRES_PASSWORD","")
    if password and password.encode() in body:raise ValueError("Refusing to export a local password")
    path=ROOT/"outputs/heuro_postgis_dump.sql";path.write_bytes(body)
    report={"file":path.relative_to(ROOT).as_posix(),"sha256":sha256(path),"bytes":len(body),"contains_local_password":False,"restore_verified":False}
    if args.verify_restore:
        # This is a fresh temporary verification copy inside OUR dedicated container.
        temporary="heuro_restore_"+uuid.uuid4().hex[:10]
        docker("createdb","-U",user,temporary)
        try:
            docker("psql","-U",user,"-d",temporary,"-v","ON_ERROR_STOP=1",input_bytes=body)
            sql="SELECT json_build_object('owners',(SELECT count(*) FROM heuro.owners),'climate',(SELECT count(*) FROM heuro.climate_observations),'nodes',(SELECT count(*) FROM heuro.graph_nodes),'edges',(SELECT count(*) FROM heuro.graph_edges),'provenance',(SELECT count(*) FROM heuro.provenance));"
            counts=json.loads(docker("psql","-U",user,"-d",temporary,"-t","-A","-c",sql).decode())
            if counts!={"owners":16,"climate":31,"nodes":412,"edges":810,"provenance":5008}:raise ValueError("Restored snapshot counts differ")
            report.update(restore_verified=True,restored_counts=counts)
        finally:
            # Remove only the disposable database created just above, never the real project database.
            docker("dropdb","-U",user,temporary)
    dump_json(ROOT/"outputs/database_dump_validation.json",report)
    print(json.dumps(report,indent=2))


if __name__=="__main__":main()
