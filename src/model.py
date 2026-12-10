"""Lightweight scikit-learn LogisticRegression model helpers for Flower FL."""

from __future__ import annotations

import numpy as np
from sklearn.linear_model import LogisticRegression

from src.dataset import NUM_CLASSES, NUM_FEATURES


def create_model(max_iter: int = 100) -> LogisticRegression:
    """Create and pre-initialize a multiclass LogisticRegression model."""
    model = LogisticRegression(
        max_iter=max_iter,
        warm_start=True,
        random_state=42,
    )
    set_initial_params(model)
    return model


def set_initial_params(model: LogisticRegression) -> None:
    """Initialize model parameters so get_model_parameters works before first fit()."""
    model.classes_ = np.arange(NUM_CLASSES)
    model.coef_ = np.zeros((NUM_CLASSES, NUM_FEATURES), dtype=np.float64)
    model.intercept_ = np.zeros((NUM_CLASSES,), dtype=np.float64)


def get_model_parameters(model: LogisticRegression) -> list[np.ndarray]:
    """Extract [coef_, intercept_] as a list of NumPy arrays."""
    return [model.coef_.copy(), model.intercept_.copy()]


def set_model_parameters(model: LogisticRegression, parameters: list[np.ndarray]) -> None:
    """Load [coef_, intercept_] into the LogisticRegression model."""
    model.classes_ = np.arange(NUM_CLASSES)
    model.coef_ = np.asarray(parameters[0], dtype=np.float64)
    model.intercept_ = np.asarray(parameters[1], dtype=np.float64)
