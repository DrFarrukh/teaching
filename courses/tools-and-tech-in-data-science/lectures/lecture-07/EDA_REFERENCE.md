# Lecture 7 — diagnostic EDA reference

One page for the board or the student desk. Every view must answer a written question and
change a decision. Decorative plots are removed.

## The six-question audit

| # | Question | Default evidence | Failure mode it catches |
|---:|---|---|---|
| 1 | What is one observation, and what is the denominator? | counts, keys, accounting table | duplicate rows, unclear percentages |
| 2 | Where is the mass, the spread and the tail? | histogram, quantiles, log scale | mean-only summaries, sentinel values |
| 3 | What is the relationship, at which unit? | correlation matrix, stratified or within-unit correlation | pooled correlation, confounding |
| 4 | Which subgroup, with which interval? | rate by group with Wilson interval | small-denominator ranking |
| 5 | Is the change real or an instrument change? | time plot with a control group | calibration drift |
| 6 | When did each column become known? | leakage table, missingness pattern | post-outcome features |

## The ten plots in this lesson

| Plot | Written question | Evidence | Decision |
|---|---|---|---|
| Distribution | Where is the mass, and is the spike real? | 14 vibration sentinels at 99.9; cost median $6,581, mean $7,429 | mask sentinels; report quantiles |
| Missingness | Is missing telemetry random? | offline 4.89% vs online 3.38% | retain a flag; never zero-fill |
| Correlation | Which relationships deserve a second look? | age–pressure 0.88; vibration–failure 0.06 | inspect shape before discarding a feature |
| Vibration bins | Does risk rise smoothly? | 2.1–2.2% below 3.5; 4.8–5.0% above | test a threshold out of sample |
| Pressure | Does high pressure cause failure? | 5.8% vs 1.6%; ages 31 vs 17; within-asset −0.04 | adjust for age or omit pressure |
| Site rates | Which sites carry more risk? | S05 6.30% [5.48, 7.24]; S06 1.44% [1.07, 1.94] | prioritise S05 for investigation |
| Small denominators | What does 100% mean with n = 8? | S05 8/8 [67.6, 100]; S06 5/8 [30.6, 86.3] | report intervals and denominators |
| Calibration | Is the fleet vibrating more? | group B +0.9 mm/s on 2026-04-01; group A flat | flag the calibration change |
| Leakage | Which column could not exist at prediction time? | future code 602/602 vs 0/16,918 | drop both post-outcome fields |
| Holdout | Does the threshold survive elsewhere? | discovery 3.7% vs 2.5%; holdout 5.7% vs 2.9% | keep as a hypothesis, not a constant |

## Wilson interval

For `k` successes in `n` trials, with `z = 1.96`:

```
p = k / n
centre = (p + z²/(2n)) / (1 + z²/n)
half   = z * sqrt(p(1-p)/n + z²/(4n²)) / (1 + z²/n)
interval = centre ± half
```

Use it for a proportion. It behaves better than the normal approximation when `k` is 0 or `n`
is small. It does not fix a biased sample or an unclear denominator.

## Three correlations for one column

| Unit | What is correlated | What it answers | This lesson |
|---|---|---|---|
| pooled asset-days | every day against every day | does a high-pressure day fail more? | +0.09 |
| between assets | asset mean pressure against asset failure rate | do high-pressure assets fail more? | +0.60 |
| within assets | demeaned pressure against demeaned failure | does pressure move with failure inside one asset? | −0.04 |

The third is the one that matters for a within-asset control decision. The second is the one that
creates the ecological illusion. The first mixes both.

## Leakage checklist

Ask of every column:

1. When was this value recorded, relative to the prediction moment?
2. Could it be computed only after the failure?
3. Is it a label derivative, a repair outcome, or a future aggregate?
4. Does it separate the label perfectly or almost perfectly?
5. If it is removed, what is the honest baseline?

In this extract: remove `next_failure_code` and `repair_hours_next_7d`.

## Memo template

**Page 1 — evidence**

- Question and decision context
- Data, grain, denominator and accounting
- Shape, anomalies and missingness
- Relationships and subgroups, with intervals

**Page 2 — decisions**

- Time and measurement drift
- Leakage and columns to remove
- What to remove, flag, adjust or test
- Limits and next steps

One sentence per finding: number, uncertainty, action. No notebook screenshots.

## Board phrases

- “A percentage without a denominator is a rumour.”
- “The mean is not a distribution.”
- “Correlation at which unit, adjusted for what?”
- “A step on one date is an instrument until proved otherwise.”
- “Perfect separation is a warning, not a discovery.”
- “Explore here, confirm there.”
