-- mart_provider_cost.sql
-- Provider rollup: total cost, volume, and cost per attributed patient (rough proxy).

CREATE OR REPLACE TABLE mart_provider_cost AS
WITH enriched AS (
  SELECT
    c.claim_id,
    c.member_id,
    c.service_date,
    c.provider_npi,
    c.allowed_amount,
    c.paid_amount,
    icd.condition_group,
    icd.acuity,
    cpt.procedure_category
  FROM stg_medical_claims c
  LEFT JOIN ref_icd10 icd ON c.icd10_dx = icd.icd10_dx
  LEFT JOIN ref_cpt cpt ON c.cpt_code = cpt.cpt_code
),
provider_patients AS (
  SELECT provider_npi, COUNT(DISTINCT member_id) AS distinct_patients
  FROM enriched
  GROUP BY provider_npi
)
SELECT
  p.provider_npi,
  d.provider_name,
  d.specialty,
  d.provider_group,
  SUM(p.allowed_amount) AS total_allowed_amount,
  SUM(p.paid_amount) AS total_paid_amount,
  COUNT(DISTINCT p.claim_id) AS claim_volume,
  COUNT(DISTINCT p.member_id) AS distinct_patients,
  (SUM(p.allowed_amount) / NULLIF(COUNT(DISTINCT p.member_id), 0)) AS cost_per_patient
FROM enriched p
LEFT JOIN stg_provider_dimension d ON p.provider_npi = d.provider_npi
GROUP BY
  p.provider_npi, d.provider_name, d.specialty, d.provider_group;
