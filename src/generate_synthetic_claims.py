"""Generate synthetic, CMS-style claims data (no PHI) and load to DuckDB.

Creates:
- raw_medical_claims
- raw_member_enrollment
- raw_provider_dimension
- raw_diagnosis_reference
- raw_procedure_reference
"""

from __future__ import annotations

import os
import random
from datetime import date, timedelta

import duckdb
import pandas as pd
from faker import Faker

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "claims.duckdb")

fake = Faker()

def _rand_date(start: date, end: date) -> date:
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, max(delta, 0)))

def build_references() -> tuple[pd.DataFrame, pd.DataFrame]:
    # ICD10 reference (toy but realistic structure)
    icd_rows = [
        {"icd10_dx": "M54.5", "condition_group": "MSK", "condition_name": "Low back pain", "acuity": "Low"},
        {"icd10_dx": "M54.4", "condition_group": "MSK", "condition_name": "Sciatica", "acuity": "Low"},
        {"icd10_dx": "I10",   "condition_group": "Cardio", "condition_name": "Hypertension", "acuity": "Low"},
        {"icd10_dx": "I21.9", "condition_group": "Cardio", "condition_name": "Acute MI", "acuity": "High"},
        {"icd10_dx": "E11.9", "condition_group": "Metabolic", "condition_name": "Type 2 diabetes", "acuity": "Low"},
        {"icd10_dx": "J18.9", "condition_group": "Resp", "condition_name": "Pneumonia", "acuity": "High"},
    ]
    icd = pd.DataFrame(icd_rows)

    # CPT reference
    cpt_rows = [
        {"cpt_code": "72100", "procedure_category": "Imaging", "procedure_subcategory": "X-ray"},
        {"cpt_code": "72148", "procedure_category": "Imaging", "procedure_subcategory": "MRI"},
        {"cpt_code": "99213", "procedure_category": "Office Visit", "procedure_subcategory": "Established patient"},
        {"cpt_code": "80053", "procedure_category": "Lab", "procedure_subcategory": "Comprehensive metabolic panel"},
        {"cpt_code": "93000", "procedure_category": "Cardio Test", "procedure_subcategory": "ECG"},
        {"cpt_code": "96372", "procedure_category": "Therapeutic", "procedure_subcategory": "Injection"},
    ]
    cpt = pd.DataFrame(cpt_rows)
    return icd, cpt

def build_providers(n: int = 40) -> pd.DataFrame:
    specialties = ["Family Medicine", "Internal Medicine", "Orthopedics", "Radiology", "Cardiology"]
    groups = ["North Medical Group", "City Health Partners", "Regional Specialists", "Community Clinic Network"]
    rows = []
    for i in range(n):
        npi = str(random.randint(1000000000, 1999999999))
        rows.append({
            "provider_npi": npi,
            "provider_name": fake.name(),
            "specialty": random.choice(specialties),
            "provider_group": random.choice(groups),
        })
    return pd.DataFrame(rows)

def build_members(n: int = 2000) -> pd.DataFrame:
    plan_types = ["HMO", "PPO", "EPO"]
    regions = ["Northeast", "Midwest", "South", "West"]
    start = date(2024, 1, 1)
    end = date(2025, 12, 31)
    rows = []
    for _ in range(n):
        member_id = str(random.randint(10_000_000, 99_999_999))
        cov_start = _rand_date(start, end - timedelta(days=90))
        cov_end = min(end, cov_start + timedelta(days=random.randint(120, 540)))
        rows.append({
            "member_id": member_id,
            "coverage_start": cov_start.isoformat(),
            "coverage_end": cov_end.isoformat(),
            "plan_type": random.choice(plan_types),
            "region": random.choice(regions),
        })
    return pd.DataFrame(rows)

def build_claims(members: pd.DataFrame, providers: pd.DataFrame, icd: pd.DataFrame, cpt: pd.DataFrame, n: int = 50_000) -> pd.DataFrame:
    start = date(2024, 1, 1)
    end = date(2025, 12, 31)
    icd_codes = icd["icd10_dx"].tolist()
    cpt_codes = cpt["cpt_code"].tolist()
    rev_codes = ["0450", "0360", "0250", "0300", "0981"]  # ER, OR, Pharmacy, Lab, Prof fees (toy)
    rows = []

    member_ids = members["member_id"].tolist()
    provider_npis = providers["provider_npi"].tolist()

    # Create a controllable signal: some providers overuse imaging for low-acuity LBP
    high_imaging_providers = set(random.sample(provider_npis, k=max(3, len(provider_npis)//12)))

    for i in range(n):
        claim_id = f"C{i+1:07d}"
        member_id = random.choice(member_ids)
        provider_npi = random.choice(provider_npis)
        service_date = _rand_date(start, end).isoformat()

        dx = random.choice(icd_codes)

        # Increase probability of LBP dx a bit
        if random.random() < 0.18:
            dx = "M54.5"

        # Procedure selection with signal
        if dx == "M54.5" and provider_npi in high_imaging_providers and random.random() < 0.55:
            cpt_code = random.choice(["72100", "72148"])  # imaging
        else:
            cpt_code = random.choice(cpt_codes)

        # Amounts: rough hierarchy
        charge = round(random.uniform(80, 2500), 2)
        if cpt_code == "72148":  # MRI more expensive
            charge = round(random.uniform(800, 3500), 2)
        allowed = round(charge * random.uniform(0.35, 0.75), 2)
        paid = round(allowed * random.uniform(0.65, 0.98), 2)

        rows.append({
            "claim_id": claim_id,
            "member_id": member_id,
            "service_date": service_date,
            "provider_npi": provider_npi,
            "icd10_dx": dx,
            "cpt_code": cpt_code,
            "revenue_code": random.choice(rev_codes),
            "charge_amount": charge,
            "allowed_amount": allowed,
            "paid_amount": paid,
        })

    return pd.DataFrame(rows)

def main() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)

    icd, cpt = build_references()
    providers = build_providers()
    members = build_members()
    claims = build_claims(members, providers, icd, cpt)

    con = duckdb.connect(DB_PATH)

    con.execute("DROP TABLE IF EXISTS raw_medical_claims")
    con.execute("DROP TABLE IF EXISTS raw_member_enrollment")
    con.execute("DROP TABLE IF EXISTS raw_provider_dimension")
    con.execute("DROP TABLE IF EXISTS raw_diagnosis_reference")
    con.execute("DROP TABLE IF EXISTS raw_procedure_reference")

    con.register("df_claims", claims)
    con.register("df_members", members)
    con.register("df_providers", providers)
    con.register("df_icd", icd)
    con.register("df_cpt", cpt)

    con.execute("CREATE TABLE raw_medical_claims AS SELECT * FROM df_claims")
    con.execute("CREATE TABLE raw_member_enrollment AS SELECT * FROM df_members")
    con.execute("CREATE TABLE raw_provider_dimension AS SELECT * FROM df_providers")
    con.execute("CREATE TABLE raw_diagnosis_reference AS SELECT * FROM df_icd")
    con.execute("CREATE TABLE raw_procedure_reference AS SELECT * FROM df_cpt")

    con.close()
    print(f"Wrote DuckDB at: {DB_PATH}")
    print("Next: python -m src.run_sql_pipeline")

if __name__ == "__main__":
    main()
