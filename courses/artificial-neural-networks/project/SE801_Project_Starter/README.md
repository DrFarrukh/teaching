# SE-801 Artificial Neural Networks — Project Starter Kit

This starter kit contains everything you need to format and submit your 6-page IEEE conference paper and Round-2 rebuttal.

## Contents

- `main.tex` — Pre-structured IEEE 2-column LaTeX template aligned with SE-801 required sections (includes `\rev{...}` blue-highlight macro for Round-2 revisions).
- `IEEEtran.cls` — Official IEEE conference class file (bundled so it compiles offline or on Overleaf).
- `references.bib` — Sample BibTeX bibliography file.
- `rebuttal_template.md` — Point-by-Point Response Table template for Round 2.
- `pre_submission_checklist.md` — Gate checks to verify before Round-1 and Round-2 uploads.

## How to Compile

### Option A — Overleaf (Recommended)
1. Upload `SE801_Project_Starter.zip` directly into Overleaf (`New Project → Upload Project`).
2. Compile `main.tex` with `pdfLaTeX`.

### Option B — Local LaTeX
```bash
pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex
```

### Option C — Microsoft Word (Allowed)
If your team uses Word, download the official **IEEE Conference Template (US Letter, 2-column)** from the IEEE Author Center (`https://www.ieee.org/conferences/publishing/templates.html`) and follow the exact same section structure and **strict 6-page limit (including references)**.

## Key Deadlines (Fall 2026)
- **Round-1 Full Draft + Code:** Sunday, 6 December 2026, 23:59 PKT
- **Instructor Reviews Returned:** Tuesday, 8 December 2026
- **Round-2 Final PDF + Highlighted PDF + Rebuttal + Final Code:** Friday, 11 December 2026, 23:59 PKT
- **Presentation & Individual Viva:** Week 15 class session
