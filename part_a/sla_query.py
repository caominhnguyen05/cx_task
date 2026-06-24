import sqlite3
import pandas as pd
from pathlib import Path

script_dir = Path(__file__).parent
output_file = script_dir / "sla_rate.csv"

conn = sqlite3.connect("./data/momo_cx_study.db")
query = """
WITH evaluated_tickets AS (
    SELECT 
        t.Ticket_id,
        t.Level,
        -- Extract the week number (00-53) from the creation date
        strftime('%W', t.Created_date) AS week_number,
        s.SLA_Camket,
        s.actual_sla_minutes,
        CASE 
            WHEN s.actual_sla_minutes <= s.SLA_Camket THEN 1 
            ELSE 0 
        END AS is_on_time
    FROM data_ticket t
    JOIN data_sla s ON t.Ticket_id = s.Ticket_id
    WHERE s.actual_sla_minutes IS NOT NULL
)
SELECT 
    week_number,
    level AS service_level,
    COUNT(Ticket_id) AS total_tickets,
    SUM(is_on_time) AS total_on_time_tickets,
    ROUND(AVG(is_on_time), 2) AS sla_on_time_rate
FROM evaluated_tickets
-- Group by both dimensions to get the granular breakdown
GROUP BY week_number, level
-- Sort chronologically by week, then by performance or service name
ORDER BY week_number ASC, sla_on_time_rate DESC;
"""
df = pd.read_sql_query(query, conn)
df.to_csv(output_file, index=False)