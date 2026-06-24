import os
import re
import sqlite3
import pdfplumber
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path

ROOT_DIR = Path(__file__).parent

PDF_PATH = ROOT_DIR / "data" / "cx_data.pdf"
DB_PATH = ROOT_DIR / "data" / "momo_cx_study.db"

TICKET_HEADERS = ["Ticket_id", "Agent_tiep_nhan", "Level", "Created_date"]
SLA_HEADERS = ["Ticket_id", "Chuyen_time", "Phanhoi_time", "SLA_Camket"]

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

def fix_overflow(df):
    """
    Some Level values (e.g. 'Thanh toán trung gian Viễn thông Tiện ích') are
    wider than the PDF column, so pdfplumber splits the overflow text into the
    Created_date cell. This function fixes those overflows.
    """
    overflow_mask = ~df["Created_date"].str.match(DATE_RE, na=False)
    if overflow_mask.any():
        df.loc[overflow_mask, "Level"] = (
            df.loc[overflow_mask, "Level"]
            + " "
            + df.loc[overflow_mask, "Created_date"].str.replace(r"\d{4}-\d{2}-\d{2}$", "", regex=True).str.strip()
        )
        df.loc[overflow_mask, "Created_date"] = (
            df.loc[overflow_mask, "Created_date"].str.extract(r"(\d{4}-\d{2}-\d{2})$")[0]
        )
        print(f"Fixed {overflow_mask.sum()} overflow rows in Created_date.")
    return df

def calculate_business_minutes(start_str, end_str):
    if not start_str or not end_str:
        return None

    start = datetime.strptime(start_str, "%Y-%m-%d %H:%M:%S")
    end = datetime.strptime(end_str, "%Y-%m-%d %H:%M:%S")

    if start >= end:
        return 0

    total_minutes = 0
    current = start

    # Step through time minute by minute
    step = timedelta(minutes=1)
    while current < end:
        # Check if weekday (0 = Monday, ..., 4 = Friday)
        if current.weekday() < 5:
            # Check if within 09:00 to 18:00
            if 9 <= current.hour <= 18:
                total_minutes += 1
        current += step

    return total_minutes

def extract_tables_from_pdf(pdf_path):
    print(f"--- Extracting tables from: {pdf_path} ---")

    ticket_rows = []
    sla_rows = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            tables = page.extract_tables()
            if not tables:
                continue

            for table in tables:
                if not table or not table[0]:
                    continue
                
                if len(table[0]) != 4:
                    break

                headers = [str(h).strip() for h in table[0] if h]

                if headers == TICKET_HEADERS:
                    print(f"[Found] Data_ticket header on Page {page_num}")
                    ticket_rows.extend(table[1:])
                elif headers == SLA_HEADERS:
                    print(f"[Found] Data_SLA header on Page {page_num}")
                    sla_rows.extend(table[1:])
                else:
                    first_row = table[0]
                    if first_row and ":" in str(first_row[1]):
                        sla_rows.extend(table)
                    else:
                        ticket_rows.extend(table)

    ticket_df = pd.DataFrame(ticket_rows, columns=TICKET_HEADERS)
    sla_df = pd.DataFrame(sla_rows, columns=SLA_HEADERS)
    
    # Add actual_sla_minutes column in the DB
    sla_df['actual_sla_minutes'] = sla_df.apply(lambda row: calculate_business_minutes(row['Chuyen_time'], row['Phanhoi_time']), axis=1)

    # Fix overflow of long Level values into the Created_date column
    ticket_df = fix_overflow(ticket_df)

    print(f"\nExtraction complete:")
    print(f"  data_ticket: {len(ticket_df)} rows")
    print(f"  data_sla:    {len(sla_df)} rows")

    return ticket_df, sla_df


def store_in_db(ticket_df, sla_df, db_path):
    if ticket_df is None or sla_df is None:
        print("Extraction failed. Database storage aborted.")
        return

    print(f"\n--- Storing Data into SQLite Database: {db_path} ---")
    connection = sqlite3.connect(db_path)

    try:
        ticket_df.to_sql("data_ticket", connection, if_exists="replace", index=False)
        print("Successfully saved table: data_ticket")

        sla_df.to_sql("data_sla", connection, if_exists="replace", index=False)
        print("Successfully saved table: data_sla")

        print("\n--- Running a test join query:")
        query = """
            SELECT t.ticket_id, t.level, s.sla_camket
            FROM data_ticket t
            JOIN data_sla s ON t.ticket_id = s.ticket_id
            LIMIT 3;
        """
        test_df = pd.read_sql_query(query, connection)
        print(test_df)

    except Exception as e:
        print(f"Database Error: {e}")
    finally:
        connection.close()
        print("Database connection closed.")


if __name__ == "__main__":
    if not os.path.exists(PDF_PATH):
        print(f"File Error: Could not find '{PDF_PATH}'.")
    else:
        df_ticket, df_sla = extract_tables_from_pdf(PDF_PATH)
        store_in_db(df_ticket, df_sla, DB_PATH)