"""
database.py
------------
Reads the reviews table from the MySQL database (Aiven) and saves it as
data/reviews.csv, which the training pipeline uses.

Needs these values in the .env file (project root):
    MYSQL_USER, MYSQL_PASSWORD, MYSQL_HOST, MYSQL_PORT, MYSQL_DATABASE, MYSQL_TABLE

Run from the project root:
    python data/database.py

WARNING: this OVERWRITES data/reviews.csv with whatever is in the table.
"""

import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

DATA_DIR = Path(__file__).resolve().parent
CSV_PATH = DATA_DIR / "reviews.csv"
CA_PATH = DATA_DIR.parent / "src" / "ca.pem"

# Aiven needs SSL, so use the certificate if it is present
connect_args = {"ssl": {"ca": str(CA_PATH)}} if CA_PATH.exists() else {}

engine = create_engine(
    f"mysql+pymysql://{os.getenv('MYSQL_USER')}:{os.getenv('MYSQL_PASSWORD')}"
    f"@{os.getenv('MYSQL_HOST')}:{os.getenv('MYSQL_PORT')}/{os.getenv('MYSQL_DATABASE')}",
    connect_args=connect_args,
)

table_name = os.getenv("MYSQL_TABLE")

if not table_name:
    raise ValueError("MYSQL_TABLE is missing from the .env file.")

try:
    with engine.connect():
        print("Database connected successfully!")

    df = pd.read_sql(f"SELECT * FROM {table_name}", engine)
    print(df.head())

    df.to_csv(CSV_PATH, index=False)
    print("CSV saved successfully!")

except Exception as e:
    print(f"Error: {e}")