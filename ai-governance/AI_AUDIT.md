# AI_AUDIT: catch and correct

Concrete cases where AI output was wrong or flawed, how it was detected, and what was changed.
Only real cases are listed. Each member adds their own.

Case 1 (caught by Daniel FOSSO): wrong requirement stated by the AI
- AI output: the AI listed "a 2-4 page progress report in English" as part of the Week 2 deliverable.
- How it was caught: I asked "Why should i write a report ? [...] It isn't in the guideline ?" and re-read the professor's guidelines: Step 2 lists analyses, baseline, benchmark and AutoML v0.1, but no separate weekly report (only the final report).
- Correction: the AI confirmed the error; Week 2 is delivered as a self-explanatory notebook (Markdown cells with justifications), which will feed the final report.

Case 2: .gitignore command that didn't work on Windows
- AI output: the AI gave echo train.csv >> .gitignore to ignore the split files.
- How it was caught: a repo check before committing showed the lines were written in the wrong encoding by PowerShell, so git ignored them, and git add . would have pushed 69 MB of CSVs.
- Correction: Add-Content -Encoding ascii, then checked with git check-ignore -v.

Case 3: unbalanced grouped split
- AI output: the AI suggested GroupShuffleSplit (grouped by domain) for the train/test split.
- How it was caught: I ran it and printed the phishing share: 40.8% in train vs 49.1% in test. Whole all-phishing platforms (web.app, firebaseapp) landed in test.
- Correction: switched to StratifiedGroupKFold (5 folds, 1 used as test): 42.7% in both, no shared domain.