-- analysis_variation.sql
-- Identify high-variance providers for a targeted service/condition cohort.
-- Example cohort: Imaging spend for low-acuity lower back pain.

CREATE OR REPLACE TABLE cohort_lbp_imaging AS
WITH enriched AS (
  SELECT
    c.claim_id,
    c.member_id,
    c.service_date,
    c.provider_npi,
    c.allowed_amount,
    icd.condition_group,
    icd.condition_name,
    icd.acuity,
    cpt.procedure_category
  FROM stg_medical_claims c
  LEFT JOIN ref_icd10 icd ON c.icd10_dx = icd.icd10_dx
  LEFT JOIN ref_cpt cpt ON c.cpt_code = cpt.cpt_code
)
SELECT *
FROM enriched
WHERE condition_group = 'MSK'
  AND condition_name = 'Low back pain'
  AND acuity = 'Low'
  AND procedure_category = 'Imaging';

CREATE OR REPLACE TABLE provider_lbp_imaging_variation AS
WITH provider_cost AS (
  SELECT
    provider_npi,
    SUM(allowed_amount) AS imaging_allowed_amount,
    COUNT(DISTINCT claim_id) AS imaging_claims,
    COUNT(DISTINCT member_id) AS patients
  FROM cohort_lbp_imaging
  GROUP BY provider_npi
),
bench AS (
  SELECT
    AVG(imaging_allowed_amount / NULLIF(patients,0)) AS avg_cost_per_patient
  FROM provider_cost
)
SELECT
  pc.provider_npi,
  d.provider_name,
  d.specialty,
  pc.imaging_allowed_amount,
  pc.imaging_claims,
  pc.patients,
  (pc.imaging_allowed_amount / NULLIF(pc.patients,0)) AS cost_per_patient,
  b.avg_cost_per_patient,
  ((pc.imaging_allowed_amount / NULLIF(pc.patients,0)) - b.avg_cost_per_patient) AS variance_vs_benchmark
FROM provider_cost pc
CROSS JOIN bench b
LEFT JOIN stg_provider_dimension d ON pc.provider_npi = d.provider_npi
ORDER BY variance_vs_benchmark DESC;
