# CONTRIBUTIONS

Module ownership, as planned in the project specification. One owner per module, and each member reviews another member's module.

| Module | Owner | What is in the repo |
|---|---|---|
| Data and evaluation | Daniel FOSSO | `notebooks/02_eda.ipynb` (data audit, duplicates, leakage checks), `splits/phiusiil_splits.csv.gz` (grouped train/test split and 5 folds) |
| Features and models | Olivia GHOUMO | `src/features.py` (Set A and Set B), `notebooks/03_models.ipynb` (baseline, grid search, Random Forest, XGBoost, Voting, external test on URL-Phish), figures in `figures/` |
| Deployment and governance | Saurel KAMGA | see below |

## Deployment and governance (Saurel KAMGA)

- Final model for the API: XGBoost on Set B, the model chosen in `03_models.ipynb`. `src/train_final.py` retrains it with the grid search parameters and saves it in `models/xgb_set_b.json`.
- API: `src/inference.py` (`predict_url`), `api/main.py` (FastAPI, `/predict` and `/health`), `tests/test_api.py`.
- Docker: `Dockerfile`, `.dockerignore`, `requirements-docker.txt`. Extra requirements for the API: `requirements-api.txt`.
- Robustness and shift analysis: `notebooks/04_robustness.ipynb` (shift between PhiUSIIL and URL-Phish, precision when phishing is rare, threshold for 1% false positives, hostname changes, blocked legitimate sites, cost of a prediction) and its figures.
- Model outside the course: character-level CNN based on URLNet (Le et al., 2018). `src/char_cnn.py`, `notebooks/05_char_cnn.ipynb`, `models/char_cnn_host.pt`, `requirements-cnn.txt`. The check of its dependence on the TLD is in `notebooks/06_cnn_no_tld.ipynb`. The CNN is not served by the API, which keeps XGBoost.
- Extra experiment: stacking of the CNN (with and without TLD) and XGBoost, and extra hostname features (keywords). `notebooks/07_stacking.ipynb`, `src/features_kw.py`, `results/stacking_results.csv`. Not used in the API.
- AI governance: consolidation of `ai-governance/` (`PROMPT_LOG.md`, `AI_AUDIT.md`, this file).

## AI governance

Each member wrote at least one entry in `PROMPT_LOG.md` and one case in `AI_AUDIT.md` (Daniel: entries 1 to 3 and case 1, Olivia: entries 4 and 5 and cases 4 and 5, Saurel: entries 6 to 8 and cases 6 and 7). The code written with the help of an AI is declared in each entry.
