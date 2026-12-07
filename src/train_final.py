"""Train the final model (XGBoost on Set B) and save it for the API.

Same choices as notebooks/03_models.ipynb:
- features: Set B (host only), computed by src/features.py
- training rows: the "train" part of the team's split (splits/phiusiil_splits.csv.gz)
- parameters chosen by the grouped grid search: max_depth=9, learning_rate=0.05, 300 trees
- seed 42

Run from the repo root:  python -m src.train_final
The model is saved in the XGBoost JSON format (stable across versions).
"""
from pathlib import Path

import pandas as pd
from sklearn.metrics import average_precision_score
from xgboost import XGBClassifier

from src.features import build_feature_table

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "xgb_set_b.json"
SEED = 42
PARAMS = dict(n_estimators=300, max_depth=9, learning_rate=0.05, random_state=SEED, n_jobs=-1)


def main():
    df = pd.read_csv(ROOT / "data" / "PhiUSIIL_Phishing_URL_Dataset.csv", usecols=["URL"]).drop_duplicates()
    splits = pd.read_csv(ROOT / "splits" / "phiusiil_splits.csv.gz")
    df = df.merge(splits, on="URL", validate="one_to_one").reset_index(drop=True)

    X = build_feature_table(df["URL"], mode="host")
    y = df["is_phishing"].values
    train = (df["split"] == "train").values
    test = (df["split"] == "test").values

    model = XGBClassifier(**PARAMS).fit(X[train], y[train])

    # Sanity check: should match the notebook (PR-AUC about 0.869 on the test set).
    score = model.predict_proba(X[test])[:, 1]
    print("Test PR-AUC:", round(average_precision_score(y[test], score), 4))

    MODEL_PATH.parent.mkdir(exist_ok=True)
    model.save_model(MODEL_PATH)
    print("Model saved:", MODEL_PATH)


if __name__ == "__main__":
    main()
