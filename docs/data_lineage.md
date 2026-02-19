# Data lineage and mapping (claims → insights)

This POC uses synthetic, CMS-style claims data (no PHI) and maps it into analytics-ready tables.

## Inputs (raw tables)

- `raw_medical_claims`
  - `member_id` (patient surrogate)
  - `provider_npi` (provider identifier)
  - `icd10_dx` (diagnosis)
  - `cpt_code` (procedure/service)
  - `revenue_code` (facility revenue classification)
  - `charge_amount`, `allowed_amount`, `paid_amount`

- `raw_member_enrollment`
  - coverage windows + plan metadata (used for cohorting and context)

- `raw_provider_dimension`
  - NPI → provider attributes (name, specialty, group)

- `raw_diagnosis_reference`
  - ICD-10 → `condition_group`, `condition_name`, `acuity`

- `raw_procedure_reference`
  - CPT → `procedure_category`, `procedure_subcategory`

## Mapping logic

### ICD-10 (clinical) → condition grouping
ICD-10 codes are mapped to:
- `condition_group` (e.g., MSK, Cardio, GI)
- `condition_name` (e.g., Low back pain)
- `acuity` (Low/High) for simple stratification

### CPT (service) → service categories
CPT codes are mapped to:
- `procedure_category` (e.g., Imaging, Office Visit, Lab)
- `procedure_subcategory` (e.g., MRI, X-ray)

### NPI → provider rollups
NPI is joined to `raw_provider_dimension` to allow:
- specialty comparisons
- provider-group comparisons

## Derived tables

### `stg_*` (clean staging)
- `stg_medical_claims`
- `stg_member_enrollment`
- `stg_provider_dimension`
- `ref_icd10`
- `ref_cpt`

### `mart_episode_cost`
Episode approximation:
- `member_id + condition_group + month`
Outputs:
- `episode_allowed_amount`, `episode_paid_amount`
- `episode_claim_count`, `episode_provider_count`

### `mart_provider_cost`
Provider rollup:
- `total_allowed_amount`, `claim_volume`, `distinct_patients`
- `cost_per_patient` (proxy)

### `provider_lbp_imaging_variation`
Targeted cohort:
- Low-acuity low back pain (MSK) + Imaging
Outputs:
- provider-level cost per patient
- variance vs benchmark

## Why this matters for customer work
This mirrors the core workflow:
**raw claims → mapping → cohort definition → comparative metrics → client-ready recommendations**
