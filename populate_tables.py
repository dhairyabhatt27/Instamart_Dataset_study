import sqlite3
import pandas as pd

# Connect to SQLite
conn = sqlite3.connect("instacart.db")

# Function to load a CSV to SQLite
def load_csv_to_sqlite(csv_path, table_name):
    df = pd.read_csv(csv_path)
    df.to_sql(table_name, conn, if_exists='replace', index=False)
    print(f"{table_name} loaded, shape: {df.shape}")

# Load all tables
load_csv_to_sqlite("data/departments.csv", "departments")
load_csv_to_sqlite("data/aisles.csv", "aisles")
load_csv_to_sqlite("data/products.csv", "products")
load_csv_to_sqlite("data/orders.csv", "orders")
load_csv_to_sqlite("data/order_products.csv", "order_products")

# Close connection
conn.close()
