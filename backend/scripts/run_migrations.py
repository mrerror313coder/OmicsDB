"""Run Alembic migrations programmatically using backend/alembic settings."""
import os
from alembic import command
from alembic.config import Config


def run_migrations():
    here = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(here)
    alembic_cfg = Config(os.path.join(project_root, "alembic.ini"))
    # Allow env var to override URL (env.py will also handle it)
    command.upgrade(alembic_cfg, "head")


if __name__ == "__main__":
    run_migrations()
    print("Migrations applied")



