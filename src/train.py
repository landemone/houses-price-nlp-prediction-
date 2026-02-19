from __future__ import annotations

import numpy as np
from sklearn.linear_model import LogisticRegression

from .config import ModelConfig


def train_classifier(
    X_train: np.ndarray, y_train: np.ndarray, config: ModelConfig
):
    if config.classifier == "xgboost":
        from xgboost import XGBClassifier
        model = XGBClassifier(
            n_estimators=200,
            max_depth=6,
            learning_rate=0.1,
            random_state=config.random_state,
            use_label_encoder=False,
            eval_metric="mlogloss",
        )
    else:
        model = LogisticRegression(
            C=config.C,
            max_iter=config.max_iter,
            random_state=config.random_state,
            solver="lbfgs",
        )
    model.fit(X_train, y_train)
    return model