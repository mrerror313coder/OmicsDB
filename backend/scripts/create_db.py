import os
import sys
import psycopg2
from urllib.parse import urlparse

uri = os.environ.get("POSTGRES_URI")
if not uri:
    print("POSTGRES_URI not set")
    sys.exit(1)

p = urlparse(uri)
host = p.hostname or "localhost"
port = p.port or 5432
user = p.username or "postgres"
password = p.password or ""

print("Connecting to Postgres host {}:{} as user {}".format(host, port, user))
try:
    conn = psycopg2.connect(host=host, port=port, user=user, password=password, dbname="postgres")
    conn.autocommit = True
    cur = conn.cursor()
    try:
        cur.execute("CREATE DATABASE omicsdb")
        print("Created database omicsdb")
    except Exception as e:
        print("Create DB failed:", e)
    finally:
        cur.close()
        conn.close()
except Exception as e:
    print("Could not connect to Postgres:", e)
    sys.exit(1)
