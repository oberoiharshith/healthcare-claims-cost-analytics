-- mart_episode_cost.sql
-- Build episode-level costs by condition group and a simple episode window.
-- Here we approximate an "episode" as member + condition_group + month.

CREATE OR REPLACE TABLE mart_episode_cost AS
WITH enriched AS (
  SELECT
    c.claim_id,
    c.member_id,
    c.service_date,
    date_trunc('month', c.service_date) AS service_month,
    c.provider_npi,
    c.allowed_amount,
    c.paid_amount,
    icd.condition_group,
    icd.condition_name,
    icd.acuity,
    cpt.procedure_category,
    cpt.procedure_subcategory
  FROM stg_medical_claims c
  LEFT JOIN ref_icd10 icd ON c.icd10_dx = icd.icd10_dx
  LEFT JOIN ref_cpt cpt ON c.cpt_code = cpt.cpt_code
)
SELECT
  member_id,
  condition_group,
  condition_name,
  acuity,
  service_month,
  SUM(allowed_amount) AS episode_allowed_amount,
  SUM(paid_amount) AS episode_paid_amount,
  COUNT(DISTINCT claim_id) AS episode_claim_count,
  COUNT(DISTINCT provider_npi) AS episode_provider_count
FROM enriched
GROUP BY
  member_id, condition_group, condition_name, acuity, service_month;
