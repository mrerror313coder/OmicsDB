"""Simple ETL script for OmicsDB

Extracts raw logs from MongoDB, transforms sequences (validation, GC%), and loads into PostgreSQL.
"""
import os
import re
import argparse
from typing import Any

import pymongo
import psycopg2
from psycopg2.extras import execute_values

MONGODB_URI = os.getenv("MONGODB_URI")
POSTGRES_URI = os.getenv("POSTGRES_URI")

DNA_RE = re.compile(r"^[ACGTNacgtn]+$")

... (non-functional reorganizations kept minimal)

