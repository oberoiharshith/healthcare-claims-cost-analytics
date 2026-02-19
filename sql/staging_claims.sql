-- staging_claims.sql
-- Standardize raw claims to a clean staging model.
-- In real life, this is where you'd normalize units, handle missing values,
-- and harmonize vendor-specific fields.

CREATE OR REPLACE TABLE stg_medical_claims AS
SELECT
  claim_id,
  member_id,
  service_date::DATE AS service_date,
  provider_npi,
  icd10_dx,
  cpt_code,
  revenue_code,
  paid_amount,
  allowed_amount,
  charge_amount
FROM raw_medical_claims;

CREATE OR REPLACE TABLE stg_member_enrollment AS
SELECT
  member_id,
  coverage_start::DATE AS coverage_start,
  coverage_end::DATE AS coverage_end,
  plan_type,
  region
FROM raw_member_enrollment;

CREATE OR REPLACE TABLE stg_provider_dimension AS
SELECT
  provider_npi,
  provider_name,
  specialty,
  provider_group
FROM raw_provider_dimension;

CREATE OR REPLACE TABLE ref_cpt AS
SELECT cpt_code, procedure_category, procedure_subcategory
FROM raw_procedure_reference;

CREATE OR REPLACE TABLE ref_icd10 AS
SELECT icd10_dx, condition_group, condition_name, acuity
FROM raw_diagnosis_reference;
