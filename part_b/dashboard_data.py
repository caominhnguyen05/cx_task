import sqlite3
import pandas as pd
from pathlib import Path

script_dir = Path(__file__).parent
output_file = script_dir / "dashboard_data.csv"

conn = sqlite3.connect("./data/momo_cx_study.db")
query = """
    SELECT 
        t.ticket_id,
        t.agent_tiep_nhan,
        t.level AS service_level,
        strftime('%W', t.created_date) AS week_number,
        s.actual_sla_minutes,
        s.sla_camket,
        CASE WHEN s.actual_sla_minutes <= s.sla_camket THEN 1 ELSE 0 END AS is_on_time
    FROM data_ticket t
    JOIN data_sla s ON t.ticket_id = s.ticket_id
    WHERE s.actual_sla_minutes IS NOT NULL;
"""
df = pd.read_sql_query(query, conn)
df.to_csv(output_file, index=False)