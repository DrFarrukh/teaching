# CS-808 Lecture 9 — Live Pacing & Cut Guide (66 Slides · 18 Cells)

| Minutes | Slides | Notebook Cells | Live Delivery Notes |
|---:|---|---|---|
| 0–12 | 1–8 | — | Open with the real story ("your own quizzes from 2 days ago"). Spend ~45 s on Slide 8 (15 cropped headers) — ask students to spot the red no-header sheets! |
| 12–30 | 9–22 | Cells 1–3 | Walk OCR → Web Chatbot 10–20 upload wall → Cloud Cost/Privacy → Local Ollama. Pause on Slides 14–16 (real scans vs. 3 models: OCR name typos, broken JSON, `"physics notes"`, `error='cores'`). Show Slide 17's `0.95` SQL mistake! Keep Slide 22 (AGY sheet grouping) brief (~1 min). |
| 30–46 | 23–32 | Cells 4–6 | Run Cells 4–6 live. Highlight Slide 26–28: filename timestamp gaps worked *once*, shuffling turns 3 blocks into 79 pieces! Keep regex simple (just the 3 real rules). |
| 46–72 | 33–45 | Cells 7–10 | Core section! Pause on Slide 36 (actual JSON -> clean text -> TF-IDF vector), Slide 39 (spy plot diagonal blocks), Slide 41–42 (`0% -> 97.9% / 100%`), and Slide 43 (3-group Word Clouds!). |
| 72–84 | 46–50 | Cell 11 | Run Cell 11 live. Emphasize putting `TfidfVectorizer` inside `Pipeline` + `GroupKFold` (46% unseen Fold-0 test words!). Inspect Slide 50's LinearSVC weights. |
| 84–98 | 51–58 | Cells 12–14 | Run Cell 12 (99.97% GPU Stage 1!), walk Slide 55 (Row vs. Column diagram), run Cell 13 (50k Parquet vs. CSV/JSONL + DuckDB pushdown) and Cell 14 (chunked streaming). |
| 98–112 | 59–65 | Cells 15–17 | Walk Slide 61 (MapReduce diagram), run Cells 15–16 (Combiner 32.8% traffic cut + Inverted Index / `df`), finish on Slide 65 (309× hot-key skew + DuckDB laptop speed). |
| 112–118 | 66 | — | 5 quick oral check questions + announce **Next Thursday (10 Dec) = Lecture 10 (Last Teaching Lecture)** and **Friday 11 Dec = Project Repo Due**. |

### If Running Short on Time
- Keep **live execution** on Cells 2, 5, 7, 8, 11, 13, 15, and 16.
- Show Slides 13, 25, 31, 45, 53, and 58 directly from the deck's captured outputs without re-running those cells live.
- **Never cut:** Slide 8 (15 header crops), Slides 14–16 (actual scan vs. 3 models), Slide 17 (0% targeted collapse), Slide 28 (timestamp shuffle warning), Slide 36 (clustering input), Slide 42–43 (98–100% chart + Word Clouds), Slide 55 (Row vs. Column Parquet), Slide 61 (MapReduce diagram).
