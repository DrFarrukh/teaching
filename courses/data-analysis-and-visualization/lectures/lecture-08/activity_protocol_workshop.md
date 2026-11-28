# Lecture 8 In-Class Workshop: Design a Data Collection Protocol (12–15 Minutes)

**Format:** Work in groups of 2–3 (no laptop required; use one notebook sheet).  
**Goal:** Move from *finding* collection bugs to *preventing* them before row #1 is ever recorded.

---

## Choose ONE Scenario for Your Group

### Option A — `ASL-IMU v2` Wearable Gesture Collection (EE / Edge-AI Track)
Your lab is launching Version 2 of the 5-IMU Jetson Nano sign-language glove to deploy across general users (not only 21–22-year-old university students). Version 1 suffered from:
- **62.8%** of samples clipping on the gyroscope ADC rail (`±32,767` at default `±250°/s` FSR)
- **Subject 2, Session 3** losing all 26 letters and **105** raw trials dropped offline for flatlines/corruption
- Subject & session IDs inferred from Excel filenames (`A_10.xlsx` modulo math)
- **25:1** imbalance (`NonGesture` = 49.5% of samples) and narrow age range (21–22)

### Option B — Multi-Hospital Cardiac Risk Data Collection (Clinical / Tabular Track)
Four hospitals want to pool patient vitals (`Age, Sex, Blood Pressure, Cholesterol, Heart Disease`) to train a shared cardiac-risk classifier. Version 1 suffered from:
- Extreme demographic & referral skew (VA Long Beach **97% male**, Switzerland **93.5% sick**, Hungary mean age **47.8** vs. VA **59.4**)
- **172 patients** coded with biologically impossible `Cholesterol = 0 mg/dL` (100% of Switzerland + 24.5% of VA)
- Fixing `0 → NaN` and running `dropna()` silently deleted **100% of Switzerland** (`123 → 0`)
- **77.8%** of blood pressure readings rounded by hand to end in `0` or `5`

---

## Your Deliverable: 4-Part Mini Collection Protocol (1 Page)

Answer concisely in bullet points:

1. **Target Population & Sampling Plan**
   - Who should the system actually work for?
   - How will you define your sampling frame and inclusion/exclusion rules so one site or demographic does not dominate?

2. **Instrument, Calibration & Intake Validation Rules**
   - Write **3 concrete automated checks** that must run *during* data collection (before saving a file or dismissing a subject/patient) to stop clipping, sentinel zeros, flatlines, or manual rounding.

3. **Metadata, Labeling & Missingness Policy**
   - List the exact **explicit metadata fields** saved with every recording/row (so nothing relies on filenames or guesswork).
   - State how missing data will be coded (`NaN` + reason code—never `0` or `-200`) and how you will check whether missingness is random or systematic (MCAR / MAR / MNAR).

4. **Ethics, Provenance & One Refused Claim**
   - List 2 essential ethical/privacy safeguards (consent, de-identification, immutable raw storage).
   - Complete this sentence: *"Even after our v2 protocol, we will refuse to claim that this dataset proves..."*

---

## Semester Project Action (Due With Your Next Project Update)

Every semester project team must include a **1-Page Dataset Collection Sheet** covering:
1. Exact data source, license, and how the data was originally collected (primary vs. secondary).
2. Target population vs. actual sampling frame (who/what is covered or missing).
3. One visual collection audit of your dataset (missingness, invalid codes, class/group skew, or sensor artifacts).
4. One explicit claim your dataset **cannot** support.
