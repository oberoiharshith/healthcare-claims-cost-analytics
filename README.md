# Healthcare Claims Cost Analytics – SQL-First Provider Variation & Client Insight

This repo is a small, **SQL-first** analytics proof-of-concept designed to match the Clarify **Data Analytics Associate** role:

- Map and interpret **claims + clinical coding** (ICD-10, CPT, NPI) into analytics-ready tables
- Use **SQL** to build provider and episode cost metrics
- Produce a **client-ready insight report**
- Document **data lineage** (where it comes from, how it’s mapped, what it means)

## 🔎 Example Insight – Provider Cost Variation

Below is a real output from the SQL pipeline identifying providers with the highest imaging cost per patient for a **low-acuity low back pain cohort**.

This mirrors a typical client question:
> *Where is there avoidable utilization and what is the financial opportunity?*

![Top variance providers](docs/images/top_variance_providers.png)

### Key takeaway
- Imaging cost per patient varies by **~$125 between providers** in this sample.
- High-variance NPIs span multiple specialties, suggesting **referral and ordering pattern differences**, not just case mix.
- This is the starting point for:
  - pathway standardization
  - site-of-care optimization
  - provider engagement

### What this demonstrates
- Claims → clinical code → analytics model mapping  
- SQL-first healthcare cost analysis  
- Cohort definition aligned to health services research workflows  
- Customer-ready insight generation




## What’s inside

- `src/generate_synthetic_claims.py` – creates synthetic, CMS-style claims tables (no PHI)
- `src/run_sql_pipeline.py` – runs the SQL pipeline in DuckDB and exports marts
- `sql/` – staging + marts (provider cost, episode cost, condition/service variation)
- `docs/data_lineage.md` – mapping + lineage explanation (ICD/CPT/NPI → metrics)
- `docs/research_question.md` – a research-style question + methodology
- `docs/client_insight_report.md` – a customer-facing report

## Quick start (local)

### 1) Create a virtualenv (recommended)
```bash
python -m venv .venv
source .venv/bin/activate
```

### 2) Install dependencies
```bash
pip install -r requirements.txt
```

### 3) Generate synthetic data
```bash
python -m src.generate_synthetic_claims
```

### 4) Run the SQL pipeline
```bash
python -m src.run_sql_pipeline
```

Outputs:
- `data/claims.duckdb` – local DuckDB database
- `data/exports/` – CSV exports of marts and summary tables

## How to use this in outreach

Send the hiring manager:
- link to the repo
- point them to:
  - `docs/client_insight_report.md`
  - `docs/data_lineage.md`
  - `sql/mart_provider_cost.sql`

## Notes
- Data is synthetic and for demonstration only.
- The SQL is written to be readable and easy to review.
