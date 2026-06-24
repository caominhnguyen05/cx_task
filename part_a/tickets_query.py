import sqlite3
import pandas as pd
from pathlib import Path

script_dir = Path(__file__).parent
output_file = script_dir / "tickets_week.csv"

conn = sqlite3.connect("./data/momo_cx_study.db")
query = """
    SELECT
        strftime('%Y', created_date) AS year,
        strftime('%W', created_date) AS week_number,
        COUNT(*) AS ticket_count
    FROM data_ticket
    GROUP BY
        strftime('%Y', created_date),
        strftime('%W', created_date)
    ORDER BY
        year,
        week_number;
"""
df = pd.read_sql_query(query, conn)
df.to_csv(output_file, index=False)