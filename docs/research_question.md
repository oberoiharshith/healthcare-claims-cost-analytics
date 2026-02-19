# Research question (health services style)

## Question
For **low-acuity low back pain**, which providers exhibit **unusually high imaging cost per patient** compared to peers?

## Why it matters
Low back pain is common and often managed conservatively. Imaging can be overused for low-acuity presentations, increasing cost without improving outcomes in many cases.

## Cohort definition (this POC)
- Condition:
  - `condition_group = 'MSK'`
  - `condition_name = 'Low back pain'`
  - `acuity = 'Low'`
- Service:
  - `procedure_category = 'Imaging'`

## Outcome / metric
- Provider-level `imaging cost per patient`:
  - `SUM(allowed_amount) / COUNT(DISTINCT member_id)`

## Benchmarking approach
- Compute peer benchmark as the mean cost per patient across providers in the cohort.
- Rank providers by variance vs benchmark.

## Caveats (what you’d handle in production)
- Risk adjustment (age/comorbidities)
- Episode definitions and washout periods
- Site-of-care (facility vs professional claims)
- Outlier handling and minimum volume thresholds
