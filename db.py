# db.py
import os
import tempfile

import pandas as pd
import psycopg2
import streamlit as st

# ----- Lazy connection (only created when first needed) -----
_connection = None

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS prediction (
    id SERIAL PRIMARY KEY,
    review TEXT NOT NULL,
    sentiment VARCHAR(20) NOT NULL,
    prob_positive REAL,
    prob_neutral REAL,
    prob_negative REAL,
    correct_sentiment VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
"""


def get_connection():
    """Create and return a PostgreSQL connection using Streamlit secrets."""
    global _connection
    if _connection is not None and not _connection.closed:
        return _connection

    pg_secrets = st.secrets["connections"]["postgres"]

    # Write the CA certificate to a temporary file (psycopg2 needs a file path)
    cert_path = None
    cert_content = pg_secrets.get("ssl_ca")
    if cert_content:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".pem", delete=False) as f:
            f.write(cert_content)
            cert_path = f.name

    try:
        _connection = psycopg2.connect(
            host=pg_secrets["host"],
            user=pg_secrets["username"],
            password=pg_secrets["password"],
            dbname=pg_secrets["database"],
            port=int(pg_secrets["port"]),
            sslmode="verify-ca" if cert_path else "require",
            sslrootcert=cert_path,
            connect_timeout=10,
        )
        _connection.autocommit = True

        # Create the table on first use (no-op if it already exists)
        with _connection.cursor() as cursor:
            cursor.execute(CREATE_TABLE_SQL)

        return _connection
    except Exception as e:
        st.error(f"Database connection failed: {e}")
        raise   # re-raise so the app knows


def save_prediction(review, sentiment, probabilities):
    conn = get_connection()
    cursor = conn.cursor()

    sql = """
    INSERT INTO prediction
    (review, sentiment, prob_positive, prob_neutral, prob_negative, correct_sentiment)
    VALUES (%s, %s, %s, %s, %s, %s)
    """

    cursor.execute(
        sql,
        (
            review,
            sentiment,
            probabilities.get("Positive", 0),
            probabilities.get("Neutral", 0),
            probabilities.get("Negative", 0),
            None,   # User can update later
        ),
    )
    cursor.close()
    # No need to commit because autocommit=True


def get_predictions(limit=500):
    """Return the latest saved predictions as a pandas DataFrame (newest first)."""
    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute(
            """
            SELECT id, review, sentiment,
                   prob_positive, prob_neutral, prob_negative, created_at
            FROM prediction
            ORDER BY id DESC
            LIMIT %s
            """,
            (limit,),
        )
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
    return pd.DataFrame(rows, columns=columns)