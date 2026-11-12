# Northline asset reliability: EDA memo

**Question.** What must be understood about the asset-day extract before a seven-day failure
model is trusted?

**Data.** 48 synthetic assets across six sites, 365 days, 17,520 unique asset-days.
There are 88 failure days and 602 label-positive
asset-days (3.44%). The raw export contains six duplicate copies.

## What the evidence supports

1. **Use the asset-day denominator.** 17,526 raw rows reduce to 17,520 asset-days.
2. **Repair cost is skewed.** Median $6,581, mean $7,429; use quantiles and a log scale.
3. **Missing telemetry is informative.** 614 offline rows fail at
   4.89% versus
   3.38% online.
4. **Vibration is threshold-like.** Failure is about 2% below 3.5 mm/s and 4.8–5.0% above it,
   but the highest bins are sparse.
5. **Pressure is confounded.** High-pressure assets fail at 5.8%
   versus 1.6%, but they are much older; within-asset
   correlation is -0.04.
6. **Site risk differs, with uncertainty.** S05 6.30%
   [5.48, 7.24] versus S06
   1.44% [1.07, 1.94].
7. **A calibration step is not a health trend.** Group B vibration jumps about 0.9 mm/s on
   2026-04-01 while the control group does not.
8. **Two columns leak the outcome.** A future failure code is present on all 602 positives and
   none of the 16,918 negatives.

## Decisions before modelling

- Drop `next_failure_code` and `repair_hours_next_7d`.
- Keep offline rows with an explicit flag; never zero-fill measurements.
- Adjust or omit pressure; do not read it as causal.
- Evaluate the 3.5 mm/s threshold on held-out sites; report the changed magnitude.
- Segment by site and calibration group before pooling.

## Limits

This is a synthetic teaching fixture, not a utility reliability study. The failure label is a
seven-day look-ahead, not a causal outcome. Associations here are hypotheses for validation, not
estimates of maintenance effects, failure probabilities or repair budgets.
