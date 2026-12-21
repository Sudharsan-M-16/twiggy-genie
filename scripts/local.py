"""Run an isolated local Postgres cluster on a Unix socket."""

import os
import subprocess
from pathlib import Path

import pgserver

official = os.getenv("CATALOGUE") == "official"
root = Path(".pg-official" if official else ".pg-local").resolve()
root.mkdir(mode=0o700, exist_ok=True)
server = pgserver.get_server(root)
env = dict(
    os.environ,
    DATABASE_URL=server.get_uri().replace("postgresql:", "postgresql+psycopg:"),
    PYTHONPATH="backend",
)
try:
    for args in [
        ["alembic", "upgrade", "head"],
        ["python", "-m", "twiggy.official", "--install"]
        if official
        else ["python", "-m", "twiggy.seed"],
        ["uvicorn", "twiggy.app:app", "--no-access-log"],
    ]:
        subprocess.run(args, env=env, check=True)
except KeyboardInterrupt:
    pass
finally:
    server.cleanup()
