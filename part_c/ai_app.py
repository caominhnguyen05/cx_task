import os
from dotenv import load_dotenv
import pdfplumber
from openai import OpenAI
import time
from pathlib import Path

load_dotenv()

ROOT_DIR = Path(__file__).parents[1]
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = "gpt-4o-mini"

PDF_PATH = ROOT_DIR / "data" / "cx_data.pdf"


def extract_all_lines(pdf_path):
    lines = []
    start_collecting = False

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()

            if not text:
                continue

            page_lines = text.split("\n")

            for line in page_lines:
                clean = line.strip()
                if not clean:
                    continue

                lower = clean.lower()

                # Detect start of suggestion section
                if "contents" in lower:
                    start_collecting = True
                    continue  # skip the header line

                if not start_collecting:
                    continue

                if lower in ["ticket_id", "agent_tiep_nhan", "level"]:
                    continue

                if lower.startswith("sla") or lower.startswith("chuyen_time"):
                    continue

                lines.append(clean)

    return lines


# Split suggestions into chunks
def chunk_list(data, chunk_size=2000):
    for i in range(0, len(data), chunk_size):
        yield data[i:i + chunk_size]


# Process one chunk
def analyze_chunk(chunk):
    prompt = f"""
You are a Customer Experience Data Analyst.

Your task is to extract issues customers are proposing for improvements.

Only extract problems users are complaining about or want improved.

Group similar issues together.

Return STRICT format:

Issues:
- issue 1
- issue 2
- issue 3

Customer feedback:
{chr(10).join(chunk)}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )

    return response.choices[0].message.content


# Final prompt for summary
def final_summary(all_chunk_outputs):
    prompt = f"""
You are a Senior CX Data Analyst.

Below are extracted CUSTOMER ISSUES from multiple data chunks.

Your task:
1. Merge duplicate or similar issues
2. Remove noise or irrelevant items
3. Group issues into clear categories
4. Rank by frequency/importance (if possible)

IMPORTANT:
- Do NOT suggest solutions, recommendations
- ONLY describe customer issues
- DO NOT use markdown symbols

OUTPUT FORMAT:

Customer Issues:

Category 1:
- issue
- issue

Category 2:
- issue
- issue

DATA:
{chr(10).join(all_chunk_outputs)}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )

    return response.choices[0].message.content


def main():
    print("1. Extracting lines...")
    lines = extract_all_lines(PDF_PATH)

    print(f"Total lines: {len(lines)}")

    print("\n2. Processing chunks...")
    chunk_outputs = []

    for i, chunk in enumerate(chunk_list(lines, 2000)):
        print(f"Processing chunk {i+1}")

        result = analyze_chunk(chunk)
        chunk_outputs.append(result)

        time.sleep(1)  # avoid rate limit

    print("\n3. Final summary...")
    final_report = final_summary(chunk_outputs)

    print("\n===== FINAL ISSUE SUMMARY =====\n")
    print(final_report)

    # Save final summary to .txt file
    output_path = ROOT_DIR / "part_c" / "final_report.txt"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(final_report)

    print(f"\nSaved final report to: {output_path}")


if __name__ == "__main__":
    main()