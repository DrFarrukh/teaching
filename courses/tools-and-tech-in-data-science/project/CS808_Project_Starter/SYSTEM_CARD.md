# System / Model Card — `<Your Project Title>`

*(Keep this concise — approximately 1 page when rendered.)*

## 1. Intended Use & Users
- **Decision Supported:** *(What concrete operational or analytical decision does this dashboard inform?)*
- **Primary Users:** *(Who uses the 4-tab Streamlit app?)*
- **Explicit Out-of-Scope / Refused Use Case:** *(Complete: "This system must NOT be used for...")*

## 2. Data Coverage & Known Biases
- **Source & Time Span:** *(Summarize raw sources and date range)*
- **Coverage Gaps:** *(Who, where, or what time periods are missing or under-sampled?)*

## 3. Modeling, Validation & Baseline Comparison
- **Split Protocol:** *(Chronological cutoff dates or `GroupKFold` entity key)*
- **Leakage Controls:** *(All imputers, scalers, encoders, and TF-IDF vectorizers fitted strictly inside `scikit-learn` `Pipeline` on training data only)*
- **Baseline vs. Final Pipeline:** *(Summarize held-out test metrics and chosen decision threshold `t*` tuned on validation only)*

## 4. Subgroup Error & Failure Modes
- **Worst-Performing Subgroup / Regime:** *(Identify where false positives or false negatives concentrate)*
- **Input Edge Cases:** *(How Tab 4 handles missing fields, unseen categories, or out-of-range inputs)*

## 5. Drift Monitoring & Maintenance Plan
- **What could break after deployment?** *(Seasonal shift, sensor recalibration, schema drift, base-rate shift)*
- **Automated Checks to Run Before Every Retrain:** *(Reference `pytest` checks + rolling validation metric trigger)*

## 6. Ethical & Privacy Considerations
- *(De-identification, unequal error costs across stakeholders, transparency of limitations)*
