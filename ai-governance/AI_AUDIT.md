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

Case 4 (caught by Olivia GHOUMO): wrong working environment and duplicated notebook

- AI output: after the virtual environment was created, the AI said to select the .venv kernel and to load the data with relative paths ("../data/..."). When the file was not found, it first said the CSV was missing from data/.
- How it was caught: the CSV was in data/. The error paths showed ~/anaconda3/lib/python3.11 instead of .venv/python3.12, so JupyterLab had been started from Anaconda, with other package versions (scikit-learn 1.2.2 instead of 1.9.1). A `find` command also showed a second notebook, 03_models.ipynb.ipynb, in the repo root. JupyterLab kept opening this old copy, so the kernel ran from the root and "../data" did not exist.
- Correction: `conda deactivate`, then `source .venv/bin/activate` and `python -m jupyter lab`, so JupyterLab uses the project environment. We deleted the duplicated notebook and kept only notebooks/03_models.ipynb. The notebook now finds the repo folder itself (ROOT), so the paths work wherever the kernel starts.

Case 5 (caught by Olivia GHOUMO): unclear and wrong setup commands

- AI output: the AI gave a Python check (`import sys, sklearn, xgboost`) without saying it had to run in a notebook, gave Windows commands for the virtual environment, and did not notice that requirements.txt contains pywinpty, a Windows-only package.
- How it was caught: the Python lines were run in the Ubuntu terminal. There, `import` is an ImageMagick command, so it took a screenshot and saved a 58 MB file named "xgboost" in the repo root. `file xgboost` showed it was a PostScript image. The machine is Ubuntu, so the Windows commands did not apply.
- Correction: we deleted the file before any commit. The AI now labels each block as terminal or notebook cell and gives Linux commands. pywinpty is marked `; sys_platform == "win32"` in requirements.txt, so pip skips it on Linux and Mac.
