# Client insight report (example)

## Executive summary
In the low-acuity low back pain cohort, imaging utilization and imaging cost vary meaningfully across providers. A subset of NPIs show imaging cost per patient well above the peer benchmark, suggesting an opportunity to reduce avoidable imaging spend through pathway standardization and referral management.

## Key findings (from `provider_lbp_imaging_variation`)
- Providers at the top of the distribution exceed the cohort benchmark on imaging cost per patient.
- High-cost providers also tend to show higher imaging claim volume per patient (utilization signal).

## Estimated opportunity (how to quantify)
A simple way to estimate savings:
1. For each high-variance provider, compute:
   - (provider cost per patient - benchmark) * patient count
2. Sum across providers above a chosen percentile (e.g., top 10%).

## Recommendations
1. **Provider-level review**: Validate whether imaging is clinically indicated for low-acuity LBP presentations.
2. **Pathway alignment**: Introduce guideline-based pathways and decision support for imaging.
3. **Referral steering**: If appropriate, steer to lower-cost imaging settings or preferred providers.
4. **Monitoring**: Track imaging cost per patient monthly and set thresholds for variance alerts.

## What I’d present live
- A ranked table of provider variance vs benchmark
- A distribution plot of cost per patient
- A short list of “next-best questions” for the client (plan design, site-of-care, referral patterns)
