"""Frozen booster, independent simulation draw. Run from apps/api."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn import metrics
from sklearn.calibration import calibration_curve
from xgboost import XGBClassifier

from ml.synthetic_generator import generate_synthetic_data

ROOT = Path(__file__).resolve().parent


def evaluate():
    model = XGBClassifier(n_jobs=1)
    path = ROOT / 'model_xgb.json'
    model.load_model(path)
    threshold = float((ROOT / 'artifacts/threshold.txt').read_text())
    df = generate_synthetic_data(10000, seed=20261224)
    y = df.pop('Diagnosis')
    assert list(df) == model.get_booster().feature_names
    assert not df.duplicated().any() and not df.isna().any().any()
    for split in ['train', 'test']:
        saved = pd.read_csv(ROOT / f'artifacts/X_{split}.csv')
        assert df.merge(saved).empty, 'Reused feature row'
    scores = model.predict_proba(df)[:, 1]
    pred = scores >= threshold
    cm = metrics.confusion_matrix(y, pred)
    tn, fp, fn, tp = cm.ravel()
    observed, means = calibration_curve(y, scores, n_bins=10)
    report = dict(seed=20261224, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  n=len(y), threshold=threshold, positives=int(y.sum()), matrix=cm.tolist(),
                  accuracy=metrics.accuracy_score(y, pred), precision=metrics.precision_score(y, pred),
                  recall=metrics.recall_score(y, pred), specificity=tn/(tn+fp),
                  f1=metrics.f1_score(y, pred), roc_auc=metrics.roc_auc_score(y, scores),
                  average_precision=metrics.average_precision_score(y, scores),
                  brier=metrics.brier_score_loss(y, scores), mean_score=float(scores.mean()),
                  calibration=list(zip(means.tolist(), observed.tolist())))
    print(json.dumps(report, indent=2))
    return report


if __name__ == '__main__':
    evaluate()
