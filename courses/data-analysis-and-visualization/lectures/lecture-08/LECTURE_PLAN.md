# Lecture 8: Data Collection — Protocols, Hardware Reality, and Collection Forensics

**Course:** AI-854 Data Analysis and Visualization (MS AI — EE & CS Cohort)  
**Duration:** 120 minutes (6:30 – 8:30 PM, optional 5–10 min break)  
**Core Question:** *How is a dataset actually born—and how do decisions made before the first line of model code decide whether an AI system generalizes, misleads, or fails?*

---

## Structure Overview (Three Sections)

| Section | Time | Focus |
|---|---|---|
| **Section 1** | 6:30–7:25 (55 min) | 2021 COVID-19 survey case; Data Collection pipeline; sampling design; primary, secondary, and synthetic/DGM collection; human labeling quality; pre-defined Biomedical protocols (SPIRIT, IRB/HIPAA, SOPs/REDCap, CONSORT, STROBE, TRIPOD+AI) translated to EE/Hardware & CS/ML protocols (FSR, calibration, schemas, APIs, FAIR, Datasheets); ethics & provenance. |
| *Break* | 7:25–7:33 (8 min) | Short break (adjustable 0–10 min) |
| **Section 2a** | 7:33–7:58 (25 min) | **Primary Hardware Collection in Depth (`ASL-IMU-10×5`):** Smart glove + 5 MPU-6050 IMUs + TCA9548A I2C MUX + Jetson Nano @ 50 Hz; 10 subjects (5M/5F, age 21–22), 5 sessions, 27 classes; deep visual audit of raw waveforms, coverage gaps, 16-bit gyro clipping (62.8% of samples), and concrete engineering solutions. |
| **Section 2b** | 7:58–8:12 (14 min) | **Secondary Multi-Site Data (4-Hospital Clinical Cohort, $N=920$):** 6 plain columns (`Hospital, Age, Sex, Blood Pressure, Cholesterol, Heart Disease`); visual audit of sampling-frame/referral bias, hidden sentinel zeros (`Cholesterol = 0`), `dropna()` wipeout of Switzerland, and human BP digit rounding. |
| **Section 3** | 8:12–8:30 (18 min) | **Collection Forensics & Protocol Design Workshop:** Plain-English MCAR/MAR/MNAR diagnosis; Primary vs. Secondary comparison; 1-page Protocol Design Workshop + Semester Project Dataset Collection Sheet. |

---

## Learning Outcomes

By the end of Lecture 8, students can:
1. Distinguish **target population**, **sampling frame**, and **observed sample**, and explain why larger non-random samples do not cure bias.
2. Select and justify **primary**, **secondary/found**, and **synthetic** data collection methods with explicit trade-offs in control, bias, cost, and ethics.
3. Translate pre-defined **Biomedical collection protocols** (SPIRIT, IRB/HIPAA, SOPs/eCRFs, CONSORT, STROBE, TRIPOD+AI) into concrete **EE/Hardware** and **CS/ML** collection rules (FSR, calibration, live QC gates, data contracts, FAIR, Datasheets).
4. Visually diagnose collection failures in real hardware and tabular datasets: **ADC saturation/clipping**, **missing sessions & flatlines**, **sampling-frame & referral bias**, **sentinel-zero coding bugs**, **non-random missingness**, and **human measurement rounding**.
5. Author a concise **Data Collection Protocol & Dataset Datasheet** before training any ML/DL model.

---

## Audited Real-Data Anchors (`outputs/results.json`)

### 1. `ASL-IMU-10×5` (Primary Hardware Collection — Lab Prototype)
- **Hardware:** 5 × MPU-6050 IMUs (thumb + 4 fingers) → TCA9548A I2C MUX → NVIDIA Jetson Nano GPIO at **50 Hz**, fixed **90-timestep (1.8 s)** windows, 6 channels (`Accel X/Y/Z`, `Gyro X/Y/Z`).
- **Cohort & Design:** 10 subjects (5M/5F, age 21–22), 5 sessions on separate days, 27 classes (`A–Z` + `NonGesture`), **2,601 raw → 2,496 clean** (`1,260` letters + `1,236` NonGesture = 49.5%).
- **Audited Problems:**
  - **62.8% of samples (1,567 / 2,496)** hit the 16-bit ADC rail (`±32,767`), overwhelmingly on **Gyroscope** (`Gyro X: 5,676`, `Gyro Y: 4,264`, `Gyro Z: 2,344`) vs. Accelerometer (`103 / 190 / 207`). Fastest letters clip most (`L: 81.2%`, `V: 79.6%`, `J: 75.0%` vs. `A: 12.2%`).
  - **Subject 2, Session 3** has only **25 samples** (`NonGesture` only — all 26 letters missing).
  - Subject/session IDs were encoded only in Excel filenames (`A_10.xlsx` modulo arithmetic) rather than inside file headers.
  - All 10 subjects are aged 21–22; `NonGesture` is ~25× larger than each letter class.
- **Concrete Solutions:** Raise MPU-6050 Gyro FSR (`±250°/s → ±1000°/s`) + live Jetson saturation alert; run live `51/51` trial & `std > 1.0` flatline gate before dismissing subject; save explicit JSON/CSV metadata headers (`subject_id, session_id, UTC, FSR`); enforce Leave-One-Subject-Out (LOSO) splits and publish an honest Datasheet.

### 2. 4-Hospital Heart Disease Cohort (Secondary Multi-Site Data, $N = 920$)
- **6 plain columns:** `Hospital · Age · Sex · Blood_Pressure · Cholesterol · Heart_Disease`.
- **Site profiles:**
  - Cleveland ($n=303$): 68.0% Male, 45.9% Disease, mean age 54.4
  - Hungary ($n=294$): 72.4% Male, 36.1% Disease, mean age 47.8
  - Switzerland ($n=123$): 91.9% Male, **93.5% Disease**, mean age 55.3, **123/123 `Cholesterol = 0`**
  - VA Long Beach ($n=200$): **97.0% Male**, 74.5% Disease, mean age 59.4, **49/200 `Cholesterol = 0`**, 56 blank BP
- **Audited Problems:**
  - **172 patients** have impossible `Cholesterol = 0 mg/dL` (100% of Switzerland + 24.5% of VA Long Beach).
  - Fixing `0 → NaN` and running naive `dropna()` drops `920 → 675` and **wipes out 100% of Switzerland (`0/123` left!)** plus half of VA (`102/200` left).
  - **65.2%** of valid Blood Pressure values end in `0` and **12.6%** end in `5` (**77.8%** total vs. 20% expected) — unmistakable human digit rounding.
