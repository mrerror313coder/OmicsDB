"""Setup Postgres DB: test connection, run alembic migrations, and seed sample data.

Usage:
  # ensure POSTGRES_URI is set in env or .env
  python backend/scripts/setup_db.py

This is a convenience wrapper that runs migrations and seeds the DB.
"""
import os
import sys
import psycopg2

from backend.scripts import run_migrations, seed_db

POSTGRES_URI = os.getenv("POSTGRES_URI")


def test_postgres_connection(uri: str) -> bool:
    try:
        conn = psycopg2.connect(uri)
        conn.close()
        return True
    except Exception as e:
        print(f"Postgres connection test failed: {e}")
        return False


def main():
    if not POSTGRES_URI:
        print("Error: POSTGRES_URI is not set. Set it in your environment (or .env file).")
        sys.exit(1)

    print("Testing Postgres connection...")
    if not test_postgres_connection(POSTGRES_URI):
        print("Cannot connect to Postgres. Ensure Postgres is running and POSTGRES_URI is correct.")
        sys.exit(2)

    print("Running migrations...")
    try:
        run_migrations.run_migrations()
    except Exception as e:
        print(f"Migrations failed: {e}")
        sys.exit(3)

    print("Seeding sample data...")
    try:
        seed_db.seed()
    except Exception as e:
        print(f"Seeding failed: {e}")
        sys.exit(4)

    print("Database setup complete.")


if __name__ == "__main__":
    main()



