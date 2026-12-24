# Bayesian A/B/C Testing Decision Engine — Execution Summary

- **Total Visitors:** 12,000 across 3 onboarding variants
- **Earliest Safe Early Stop (`Simplified_2Step`):** N = 1,800 visitors (**85.0% faster** than fixed-horizon run)
- **ROPE Band:** ±0.50 pp | **Expected Loss Stop Threshold:** 0.050 pp

## Posterior Results & Decisions

| Variant | Conv Rate | 95% CrI | RPV (USD) | P(Beat Ctrl) | Exp Loss (Conv) | Decision |
|---|---:|---|---:|---:|---:|---|
| Social_Proof_Nudge | 12.75% | [11.75%, 13.82%] | $8.23 | 93.78% | 1.6842 pp | INCONCLUSIVE / KEEP TESTING |
| Simplified_2Step | 14.44% | [13.38%, 15.56%] | $9.54 | 99.99% | 0.0037 pp | SHIP (Clear Winner) |
| Control | 11.62% | [10.67%, 12.65%] | $7.05 | 0.00% | 2.8083 pp | Baseline |
