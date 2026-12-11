"""
Shared helpers for phase2_summary.py and phase3_products.py.

The queries live only in sql/*.sql, so the Python scripts and the SQL files
can no longer drift apart.
"""

import csv
import os
import sqlite3
import sys

DATABASE_NAME = "instacart.db"
SQL_DIR = "sql"


def connect():
    # sqlite3.connect() silently creates an empty file if the DB is missing,
    # which used to make every query fail with "no such table".
    if not os.path.exists(DATABASE_NAME):
        sys.exit(f"ERROR: {DATABASE_NAME} not found. Run populate_tables.py first.")
    return sqlite3.connect(DATABASE_NAME)


def read_sql(filename):
    with open(os.path.join(SQL_DIR, filename), encoding="utf-8") as f:
        return f.read()


def export_query(conn, sql_file, output_folder, csv_name, description):
    print(f"\n{'=' * 70}\n{description}\n{'=' * 70}")
    try:
        cursor = conn.execute(read_sql(sql_file))
        columns = [d[0] for d in cursor.description]
        rows = cursor.fetchall()
    except Exception as e:
        print(f"✗ ERROR in {sql_file}: {e}")
        return False

    os.makedirs(output_folder, exist_ok=True)
    with open(os.path.join(output_folder, csv_name), "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)

    print(f"✓ Exported {len(rows)} rows to: {csv_name}")
    if rows:
        print("  " + " | ".join(columns))
        for row in rows[:5]:
            print("  " + " | ".join(str(x)[:20] for x in row))
    return True


def run_exports(title, output_folder, exports):
    """exports: list of (sql_file, csv_name, description). Exits non-zero on any failure."""
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")
    conn = connect()
    try:
        failed = [e[0] for e in exports if not export_query(conn, e[0], output_folder, e[1], e[2])]
    finally:
        conn.close()

    print("\n" + "=" * 70)
    if failed:
        print(f"✗ {len(failed)} of {len(exports)} queries FAILED: {', '.join(failed)}")
        sys.exit(1)
    print(f"✅ All {len(exports)} exports saved to: {os.path.abspath(output_folder)}")
