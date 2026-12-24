"""Separate research experiment. Never overwrite the served artifact."""
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import f1_score
from xgboost import XGBClassifier

from ml.data_engine import partitions


def train_model():
    train, tune, test = partitions()
    model = XGBClassifier(n_estimators=500, max_depth=5, learning_rate=.05,
                          objective='binary:logistic', random_state=42, n_jobs=1)
    model.fit(train.drop(columns='Diagnosis'), train.Diagnosis)
    scores = model.predict_proba(tune.drop(columns='Diagnosis'))[:, 1]
    threshold = max(np.arange(1, 100)/100, key=lambda t: f1_score(tune.Diagnosis, scores >= t))
    final = model.predict_proba(test.drop(columns='Diagnosis'))[:, 1]
    out = Path('experiment')
    out.mkdir(exist_ok=True)
    model.save_model(out / 'candidate.json')
    report = dict(threshold=threshold, synthetic_f1=f1_score(test.Diagnosis, final >= threshold))
    (out / 'report.json').write_text(json.dumps(report))


if __name__ == '__main__':
    train_model()
