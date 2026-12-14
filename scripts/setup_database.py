# BEGINNER READING NOTES
# Prepares ignored local database settings with a random password and starts the isolated
# Docker Compose database. This is setup, not extraction.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Start the isolated project database without putting its password in Git."""

import secrets
import subprocess
import time
from database import connect
from project import ROOT


# Easy explanation: Prepare local private database settings and start the isolated project
# Docker database, waiting for readiness.
def main():
    env_path = ROOT / ".env"
    if not env_path.exists():
        # Make a local random password. Never print it or commit it.
        env_path.write_text("# Local database settings; ignored by Git.\nPOSTGRES_USER=heuro\nPOSTGRES_DB=heuro\n"
            + "POSTGRES_PASSWORD=" + secrets.token_urlsafe(24) + "\nPOSTGRES_HOST=127.0.0.1\nPOSTGRES_PORT=5439\n", encoding="utf-8")
    subprocess.run(["docker", "compose", "-p", "heuro-task", "up", "-d", "db"], cwd=ROOT, check=True)
    # Give only this new database time to initialize. Other containers are untouched.
    last_error = None
    for attempt in range(30):
        try:
            with connect("postgres") as connection:
                connection.execute("SELECT 1")
            print("Project PostgreSQL is ready at 127.0.0.1:5439 (password kept local).")
            return
        except Exception as error:
            last_error = type(error).__name__
            time.sleep(2)
    raise RuntimeError(f"Database did not become ready: {last_error}. Check Docker Desktop and the project service.")


if __name__ == "__main__":
    main()
