"""Repeated stratified cross-validation for text-only, URL-only and fusion.

The weights are fixed a priori to the deployed bundle values (65% text, 35% URL).
No parameter is tuned on the evaluation folds.
"""
from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
import sys
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import RepeatedStratifiedKFold
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis import BASE, url_matrix
from src.metrics import measure


def main():
    pairs_path = BASE / "data" / "paired_reels.csv"
    bundle_path = BASE / "models" / "bundle.joblib"
    pairs = pd.read_csv(pairs_path)
    if not {"text", "url", "label"}.issubset(pairs.columns):
        raise ValueError("paired_reels.csv doit contenir text, url, label")
    if pairs["label"].nunique() != 2 or len(pairs) < 40:
        raise ValueError("Corpus apparié insuffisant ou une seule classe")

    bundle = joblib.load(bundle_path)
    texts = pairs["text"].fillna("").astype(str).tolist()
    urls = pairs["url"].fillna("").astype(str).tolist()
    y = pairs["label"].astype(int).to_numpy()
    p_text = bundle["text_advanced"].predict_proba([t[:25000] for t in texts])[:, 1]
    p_url = bundle["url_xgb"].predict_proba(url_matrix(urls))[:, 1]
    weights = bundle.get("weights", {"text": 0.65, "url": 0.35})
    w_text = float(weights.get("text", 0.65))
    w_url = float(weights.get("url", 0.35))
    total = w_text + w_url
    if total <= 0:
        raise ValueError("Poids de fusion invalides")
    w_text, w_url = w_text / total, w_url / total
    scores = {
        "text_only": p_text,
        "url_only": p_url,
        "fusion": w_text * p_text + w_url * p_url,
    }

    splitter = RepeatedStratifiedKFold(n_splits=4, n_repeats=10, random_state=42)
    rows = []
    for fold, (_, test_idx) in enumerate(splitter.split(np.zeros(len(y)), y), start=1):
        for method, probability in scores.items():
            result = measure(y[test_idx], probability[test_idx])
            rows.append({"fold": fold, "method": method, **result})

    summary = {}
    frame = pd.DataFrame(rows)
    for method, group in frame.groupby("method"):
        summary[method] = {}
        for metric in ["accuracy", "macro_f1", "recall_phishing", "precision_phishing", "fpr", "pr_auc"]:
            values = group[metric].astype(float)
            summary[method][metric] = {
                "mean": float(values.mean()),
                "std": float(values.std(ddof=1)),
            }
        summary[method]["n_folds"] = int(len(group))

    meta = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "protocol": "RepeatedStratifiedKFold 4 folds x 10 repeats; threshold 0.5; fixed weights, no tuning",
        "n_pairs": int(len(y)),
        "class_counts": {"legitimate": int((y == 0).sum()), "phishing": int((y == 1).sum())},
        "weights": {"text": w_text, "url": w_url},
        "metrics_mean_std": summary,
        "limitations": [
            "Seulement 128 couples dans le corpus apparié.",
            "Le label du couple provient de l'email; il ne constitue pas une annotation indépendante de chaque URL.",
            "33 groupes de domaines des URL appariées recouvrent le corpus URL d'entraînement selon l'audit antérieur.",
            "Validation exploratoire; elle ne remplace pas un test externe par campagne et dans le temps.",
        ],
    }
    (BASE / "models" / "fusion_cv_metrics.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    frame.to_csv(BASE / "models" / "fusion_cv_folds.csv", index=False)
    print(json.dumps(meta, indent=2, ensure_ascii=False))
    return meta


if __name__ == "__main__":
    main()
