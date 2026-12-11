"""
Build instacart.db from the Instacart CSVs in data/.

- Creates the tables from sql/create_tables.sql (keys and types), instead of
  letting pandas guess the schema.
- Loads big files in chunks so the 33M-row order_products data doesn't have to
  fit in memory at once.
- Loads order_products__prior.csv + order_products__train.csv directly, so
  running merge_csvs.py first is no longer required (if data/order_products.csv
  already exists, it is used instead).
- Builds indexes from sql/create_indexes.sql after loading.
"""

import os
import sqlite3
import sys

import pandas as pd

DATA_DIR = "data"
DATABASE_NAME = "instacart.db"
SQL_DIR = "sql"
CHUNK_SIZE = 500_000


def run_sql_file(conn, filename):
    with open(os.path.join(SQL_DIR, filename), encoding="utf-8") as f:
        conn.executescript(f.read())


def load_csv(conn, csv_path, table_name):
    if not os.path.exists(csv_path):
        sys.exit(f"ERROR: missing file {csv_path}")
    total = 0
    for chunk in pd.read_csv(csv_path, chunksize=CHUNK_SIZE):
        chunk.to_sql(table_name, conn, if_exists="append", index=False)
        total += len(chunk)
    conn.commit()
    print(f"{table_name}: loaded {total:,} rows from {csv_path}")


def main():
    conn = sqlite3.connect(DATABASE_NAME)
    try:
        run_sql_file(conn, "create_tables.sql")

        for name in ["departments", "aisles", "products", "orders"]:
            load_csv(conn, os.path.join(DATA_DIR, f"{name}.csv"), name)

        merged = os.path.join(DATA_DIR, "order_products.csv")
        if os.path.exists(merged):
            load_csv(conn, merged, "order_products")
        else:
            load_csv(conn, os.path.join(DATA_DIR, "order_products__prior.csv"), "order_products")
            load_csv(conn, os.path.join(DATA_DIR, "order_products__train.csv"), "order_products")

        print("Building indexes...")
        run_sql_file(conn, "create_indexes.sql")
        print(f"Done: {DATABASE_NAME}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
