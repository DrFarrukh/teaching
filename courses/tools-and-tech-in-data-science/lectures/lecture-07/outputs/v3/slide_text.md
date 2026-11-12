# CS-808 Lecture 7 V3 — slide text

Generated from the built deck alignment. Cell references count every visible notebook cell.

## Slide 1 — Exploratory data analysis: trust the data before the model
**Section:** Opening  

Opening frame: Week 7 is not a chart tour. It is a quality and decision audit. The same synthetic Northline utility continues from Lecture 6, now at asset-day grain.

## Slide 2 — After SQL: from query to judgment
**Section:** Opening  

Lecture 6 produced a queryable, validated cohort. Week 7 asks whether the columns mean what a model would assume. Do not re-teach SQL.

## Slide 3 — Six questions before a model
**Section:** The audit contract  
**Notebook cells:** 3  

These six questions organise the notebook. Every chart in the deck maps to one of them. A chart that does not change a decision is removed.

## Slide 4 — One case, one row, one label
**Section:** The audit contract  
**Notebook cells:** 4, 7, 8  

State the unit before reading any result. The extract is synthetic; the label is a seven-day look-ahead. Two columns are recorded after the outcome and will be removed.

## Slide 5 — The denominator comes first
**Section:** Denominator and shape  
**Notebook cells:** 7  

DEMO cell 7. 17,526 raw rows contain six exact copies. After deduplication there are 17,520 asset-days. The accounting table is an assertion, not a description.

## Slide 6 — A label is not an event
**Section:** Denominator and shape  
**Notebook cells:** 8  

DEMO cell 8. There are 88 failure days and 602 label-positive asset-days. A positive row is a day that can see a failure in the next seven days. The denominator for prevalence is all 17,520 asset-days.

## Slide 7 — Shape and spread before the model
**Section:** Denominator and shape  
**Notebook cells:** 10  

DEMO cell 10. Pressure and vibration are roughly symmetric; alarms and days-since-service are not. Report median and quantiles, not only the mean. Cost is reported only on failure days.

## Slide 8 — Sentinels and skew
**Section:** Denominator and shape  
**Notebook cells:** 12  

DEMO cell 12. The vibration axis uses a log scale so the main mass and the 14 values at 99.9 are both visible. A log scale clarifies a tail; it does not make a sentinel valid. Repair cost is right-skewed.

## Slide 9 — Anomalies become decisions
**Section:** Denominator and shape  
**Notebook cells:** 13  

DEMO cell 13. Every anomaly rule has a row count and an action. Mask impossible values; retain offline rows with a flag; do not impute structural cost missingness.

## Slide 10 — Missing telemetry is a finding
**Section:** Denominator and shape  
**Notebook cells:** 11  

DEMO cell 11. Offline asset-days fail at 4.89% versus 3.38% online. The mechanism is informative. A silent dropna() would remove higher-risk rows and shrink the denominator.

## Slide 11 — Correlation at which unit?
**Section:** Relationships and subgroups  
**Notebook cells:** 15  

DEMO cell 15. Age and pressure move together at 0.88. Vibration and failure look almost uncorrelated in the pooled matrix, yet the binned curve is not flat. A pooled correlation is a first look.

## Slide 12 — Risk is threshold-like, not linear
**Section:** Relationships and subgroups  
**Notebook cells:** 16  

DEMO cell 16. Failure is about 2% below 3.5 mm/s and 4.8–5.0% above it. The highest bin has only nine rows, so its interval is wide. The threshold is a hypothesis, not a law.

## Slide 13 — Pressure is confounded by age
**Section:** Relationships and subgroups  
**Notebook cells:** 18  

DEMO cell 18. High-pressure assets fail more often (5.8% versus 1.6%) but are 31 versus 17 years old. Within one asset, pressure carries almost no failure signal.

## Slide 14 — The same column, three correlations
**Section:** Relationships and subgroups  
**Notebook cells:** 17  

DEMO cell 17. Pooled asset-days +0.09, between assets +0.60, within assets -0.04. The unit of analysis changes the answer. State the unit before naming an association.

## Slide 15 — Sites differ, and the intervals are tight
**Section:** Relationships and subgroups  
**Notebook cells:** 20  

DEMO cell 20. With 2,920 asset-days per site, S05 is 6.30% [5.48, 7.24] and S06 is 1.44% [1.07, 1.94]. The intervals do not overlap. That is a precise site difference, not a causal effect.

## Slide 16 — Percentages with n = 8 are fragile
**Section:** Relationships and subgroups  
**Notebook cells:** 21  

DEMO cell 21. S05 has 8/8 assets with at least one failure, interval [67.6, 100]. S06 has 5/8, interval [30.6, 86.3]. The ranking is coarse when the denominator is assets.

## Slide 17 — A step on one date is a sensor event
**Section:** Time and leakage  
**Notebook cells:** 23  

DEMO cell 23. Group B vibration jumps by about 0.9 mm/s on 2026-04-01 while group A stays near its previous level. A synchronized step across half the fleet is a calibration event until proved otherwise.

## Slide 18 — The failure rate does not step with it
**Section:** Time and leakage  
**Notebook cells:** 24  

DEMO cell 24. Group A failure rate changes by +2.13 percentage points; group B by -1.29. The change is small, inconsistent and not aligned with the sensor step. Do not read the step as a health trend.

## Slide 19 — Post-outcome columns predict perfectly
**Section:** Time and leakage  
**Notebook cells:** 27  

DEMO cell 27. next_failure_code is present on all 602 positive rows and absent on all 16,918 negative rows. Perfect separation is a warning, not a discovery. The column could not exist at prediction time.

## Slide 20 — Remove the leak, record why
**Section:** Time and leakage  
**Notebook cells:** 26  

DEMO cell 26. next_failure_code and repair_hours_next_7d are recorded after the outcome. Drop both before any model and document the decision in the data card. A leak left in a notebook becomes a leak in production.

## Slide 21 — Explore here, confirm there
**Section:** Confirmation and memo  
**Notebook cells:** 29  

DEMO cell 29. The 3.5 mm/s threshold was suggested on S01–S03 and tested on S04–S06. Direction replicates; magnitude does not. A held-out check is a confirmation, not a decoration.

## Slide 22 — Direction replicates, magnitude does not
**Section:** Confirmation and memo  
**Notebook cells:** 29  

DEMO cell 29. The holdout table reports counts and Wilson intervals. The threshold is a hypothesis for a monitoring rule, not a universal constant. Report the changed magnitude rather than hiding it.

## Slide 23 — The decision log is the output
**Section:** Confirmation and memo  
**Notebook cells:** 31  

DEMO cell 31. Nine findings, each with evidence, a decision and residual risk. This is the bridge between the notebook and the memo. A finding without a decision is unfinished work.

## Slide 24 — The memo is the deliverable
**Section:** Confirmation and memo  
**Notebook cells:** 32  

DEMO cell 32. The memo is two pages: question, data, evidence, decisions, limits and next steps. It is written for a decision-maker, not for the notebook author.

## Slide 25 — Every plot answers a written question
**Section:** Limits and hand-off  
**Notebook cells:** 12, 15, 16, 18, 20, 21, 23, 27, 29  

Ten diagnostic plots, ten written questions. Decorative charts are removed. The plot log records question, chart, finding and decision.

## Slide 26 — What this EDA cannot say
**Section:** Limits and hand-off  

State the limits before questions. The fixture is synthetic; 88 events are few; the label is a seven-day look-ahead; no maintenance effect, failure probability or repair budget is identified.

## Slide 27 — Reproducibility: hashes, not memory
**Section:** Limits and hand-off  
**Notebook cells:** 4, 33  

The notebook verifies every input hash, saves the deduplicated analysis frame, the plot log, the findings and the memo. The deck builder rejects stale assets. No HTTP request is sent.

## Slide 28 — In-class audit: 45 minutes, six questions
**Section:** Limits and hand-off  

Students work in pairs on a new extract. Each plot must answer a written question. Decorative or redundant plots receive no credit. The deliverable is a two-page memo.

## Slide 29 — Exit check: defend the decision
**Section:** Limits and hand-off  

Exit questions: denominator, shape, missingness, nonlinearity, confounding, uncertainty, drift, leakage, decision. Ask for one number and one action per answer.

## Slide 30 — Week 8: the memo becomes a project data card
**Section:** Limits and hand-off  

Bridge to Week 8. The EDA memo supplies the unit, quality risks, missingness policy, leakage decisions and validation questions for Project Milestone 1.
