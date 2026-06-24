# Case Study - Customer Experience

This repository contains the source code, SQL queries, and output files used to complete the CX case study.

## Overview

The workflow consists of three stages:

1. Extract ticket and SLA data from the provided PDF and store them in a SQLite database.
2. Generate CSV outputs for the analytical questions in Parts A and B.
3. Analyze customer feedback in Part C using an LLM-based summarization pipeline.

---

## Setup

First, create a Python virtual environment.

Then, install the required dependencies:

```bash
pip install -r requirements.txt
```

---

## Database Creation

The first step is to extract the `Data_ticket` and `Data_SLA` tables from the provided PDF and store them in a SQLite database.

To create the database:

```bash
python main.py
```

This will generate the SQLite database used by all subsequent analyses.

---

## Part A: SQL Analysis

### 1. Weekly Ticket Volume

Generates a CSV file containing the number of tickets created per week.

```bash
python part_a/tickets_query.py
```

### 2. SLA On-Time Rate

Generates a CSV file containing SLA compliance metrics by week and service level.

```bash
python part_a/sla_query.py
```

---

## Part B: Dashboard Dataset

Creates a CSV dataset for import into Google Data Studio to support dashboard development.

```bash
python part_b/dashboard_data.py
```

---

## Part C: Customer Feedback Analysis

This section identifies customer improvement suggestions using OpenAI's `gpt-4o-mini` model.

Because the dataset contains a large number of comments, the workflow:

1. Splits customer feedback into manageable chunks.
2. Generates a summary for each chunk.
3. Produces a final consolidated summary across all customer suggestions.

### Requirements

Create a `.env` file in the project root and add your OpenAI API key:

```env
OPENAI_API_KEY=your_api_key_here
```

### Run

```bash
python part_c/ai_app.py
```

---

## Project Structure

```text
.
├── main.py
├── part_a/
│   ├── tickets_query.py
│   └── sla_query.py
├── part_b/
│   └── dashboard_data.py
├── part_c/
│   └── ai_app.py
├── data/
├── requirements.txt
└── README.md
```

## Outputs

The generated CSV files included in this repository can be reproduced by running the scripts described above.
