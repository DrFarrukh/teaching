# CS-808 Lecture 9 — Text Pipelines, TF-IDF & Scalable Data Processing

**Week 13 · ~115 minutes teaching · Plain-English V3 Deck (66 Slides · 20 Figures · 18 Executed Notebook Cells)**

Built 100% around the real **117-page handwritten quiz-sorting case study** (`ANN Quiz 2` = 40 pages, `ANN Quiz 3` = 29 pages, `Tools Quiz 2` = 48 pages) from **2 December 2026**.

## Central Question

> **Why did local LLMs score 0% when asked to sort your own 117 scanned quiz sheets — and how do light regex, TF-IDF sparse pipelines, Parquet, and MapReduce turn raw noisy VLM text into a 98%–100% reproducible, scalable system?**

## Learning Outcomes

By the end of Lecture 9, students can:
1. Explain why standard OCR fails on messy handwriting/math, why web chatbots block at ~10–20 uploads, and why cloud APIs raise cost and privacy concerns — motivating local batch VLM extraction into crash-safe **JSONL**.
2. Diagnose why both specific/targeted prompts (`0%` on Tools via `"Quiz 2"` anchoring) and agnostic LLM clustering (`0` assigned / `"Physics Notes"` / `think=on` 8k-token loop) collapsed in Phase 2.
3. Apply practical regex cleaning (stripping symbols, fixing spaces, masking 6-digit student IDs) without mutating raw files, and explain why filename timestamps are fragile in production.
4. Compare tokenization, stop-words, bigrams `(1, 2)`, stemming vs. lemmatization, Bag-of-Words (`81.2%`), and **TF-IDF** (`97.9%` / `100.0%`), and store text matrices as **sparse CSR** (never `.toarray()` at scale).
5. Build a leak-free supervised text `Pipeline([("tfidf", ...), ("clf", LinearSVC)])` with `GroupKFold` (avoiding vocabulary/IDF leakage and random student splits).
6. Measure pipeline bottlenecks first, convert large text logs to **Parquet** for columnar reads / **DuckDB** pushdown / **chunked streaming**, and formulate Word Count & Distributed TF-IDF (**Inverted Index + `df`**) as **Map → Combiner → Shuffle → Reduce** (including hot-key skew and when a single laptop beats a cluster).

## Teaching Sequence (66 Slides · 18 Executed Cells)

| Minutes | Slides | Notebook Cells | Section |
|---:|---|---|---|
| 0–12 | 1–8 | — | Opening, real 117-page problem, pipeline diagram, 3 sample scans per quiz, 15 cropped headers |
| 12–30 | 9–22 | Cells 1–3 | Sec 1: Standard OCR vs. Cloud vs. Local VLMs, Image vs. 3-Model OCR comparisons, Specific & Agnostic LLM Phase-2 failures, brief AGY sheet-grouping context |
| 30–46 | 23–32 | Cells 4–6 | Sec 2: 3 practical regex rules + ID masking, fragile filename timestamp warning, tokens, stop-words, bigrams, stemming vs. lemmatization |
| 46–72 | 33–45 | Cells 7–10 | Sec 3: BoW vs. TF-IDF, actual clustering input anatomy, sparse CSR memory, exact `ml_phase2` reproduction (`0% -> 98% / 100%`), 3-group word clouds, 2D SVD map, error check |
| 72–84 | 46–50 | Cell 11 | Sec 4: Supervised text `Pipeline`, vocabulary/IDF leakage autopsy, `GroupKFold`, top LinearSVC word weights |
| 84–98 | 51–58 | Cells 12–14 | Sec 5: Bottleneck profile (99.97% GPU Stage 1), Row vs. Column storage, 50k-page JSONL/CSV/Parquet + DuckDB benchmark, chunked streaming |
| 98–112 | 59–65 | Cells 15–17 | Sec 6: Map → Combiner → Shuffle → Reduce (Word Count + Inverted Index/`df`), 309× hot-key skew, laptop DuckDB vs. cluster |
| 112–118 | 66 | Cell 18 | 5-question plain-English exit check + bridge to **Week 14 (Lecture 10 — Last Teaching Lecture)** & Fri 11 Dec Project Submission |

## Audited Key Numbers (100% Verified From `outputs/results.json`)

- **Dataset:** 117 real scanned pages (`ANN_Quiz_2`: 40, `ANN_Quiz_3`: 29, `Tools_Quiz_2`: 48).
- **LLM Phase-2 Failures:** Targeted `lfm3-vl` v1 = `0.0%`, v2 (+unclear, used `1/117`) = `0.0%`, `lfm3-omni` = `0.0%` (all 16 Tools votes were wrong ANN pages). Clear example: `IMG_20261201_155503.jpg` predicted `"ANN Quiz 2"` (`conf=0.95`) while citing *"Handwritten SQL quiz questions"*. Agnostic LLM `think=off`: `0/117` assigned (`lfm3-vl`, `lfm3-omni`); `think=on`: empty/error across all models.
- **Classical ML Phase 2 (`ml_phase2` reproduction):**
  - `lfm3-vl (1.7B)` + **BoW**: Tools `81.2%` · 3-Way `73.5%`
  - `lfm3-vl (1.7B)` + **TF-IDF**: Tools **`97.9%`** · ANN vs. Tools **`99.1%`** · 3-Way `84.6%` (`3.0 s/page`)
  - `qwen3.5:4b (4.7B)` + **TF-IDF**: Tools **`100.0%`** · ANN vs. Tools **`100.0%`** · 3-Way **`94.9%`** (`10.0 s/page`)
  - `lfm3-omni (2.2B)` + **TF-IDF**: Tools `83.3%` (15 empty text lists + 6 broken JSONs + verbose summaries)
- **Sparse Matrix:** `117 × 2,485`, `94.52%` zeros (`187 KB` CSR vs. `2.27 MB` dense; at 100k docs: `91.6 MB` CSR vs. `37.3 GB` dense).
- **Supervised Text Pipeline:** `LinearSVC` clean `GroupKFold` = **`96.2%`** (`LogReg` = `95.4%`), safely handling `46.0%` unseen Fold-0 test words.
- **50,000-Page Storage & Engine Scale:** JSONL `61.37 MB` vs. CSV `56.22 MB` vs. Parquet **`20.1 MB`** (`3.1×` smaller); 2-column selective read: CSV ~`46 ms` vs. Parquet/DuckDB **`3.5–4.0 ms`**; Combiner cuts MapReduce shuffle by **`32.8%`** (`18,955 -> 12,738` pairs); `'and'` has **`309×`** median key skew.
