"""Create the MySQL database defined in DATABASE_URL (or prompt for connection).

Usage:
  python scripts/create_db.py

The script reads `DATABASE_URL` from a .env file at project root if present.
Example DATABASE_URL: mysql+pymysql://user:pass@127.0.0.1:3306/weather_db
"""
import os
from urllib.parse import urlparse, unquote
from dotenv import load_dotenv

try:
    import pymysql
except Exception:
    raise SystemExit("pymysql is required. Install with: pip install pymysql")

load_dotenv()

raw = os.getenv("DATABASE_URL")

if raw:
    parsed = urlparse(raw)
    user = unquote(parsed.username) if parsed.username else None
    password = unquote(parsed.password) if parsed.password else None
    host = parsed.hostname or "127.0.0.1"
    port = parsed.port or 3306
    db_name = parsed.path.lstrip('/') or "weather_db"
else:
    print("DATABASE_URL not found in .env. I'll ask for connection details.")
    user = input("MySQL user (e.g. root): ") or "root"
    password = input("MySQL password: ")
    host = input("MySQL host (default 127.0.0.1): ") or "127.0.0.1"
    port = int(input("MySQL port (default 3306): ") or 3306)
    db_name = input("Database name to create (default weather_db): ") or "weather_db"

print(f"Connecting to MySQL server {host}:{port} as user '{user}' to create database '{db_name}'...")

try:
    conn = pymysql.connect(host=host, user=user, password=password, port=port, charset='utf8mb4')
    conn.autocommit(True)
    cur = conn.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    print(f"Database '{db_name}' created or already exists.")
    cur.close()
    conn.close()
except pymysql.err.OperationalError as e:
    print("OperationalError:", e)
    print("Check your credentials, server status, and network connectivity.")
    raise
except Exception as e:
    print("Error creating database:", e)
    raise
