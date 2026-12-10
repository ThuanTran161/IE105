"""Dataset loading and stratified partitioning for Flower Federated Learning (Iris)."""

from __future__ import annotations

import numpy as np
from sklearn.datasets import load_iris
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import StandardScaler

NUM_CLASSES = 3
NUM_FEATURES = 4


def load_client_data(
    client_id: int,
    num_clients: int = 2,
    test_size: float = 0.2,
    random_state: int = 42,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Load the Iris dataset and return a stratified partition for a specific client.

    Every client receives a stratified subset of the training split so that all
    3 Iris classes are always present on every client (preventing LogisticRegression
    parameter shape mismatch during FedAvg aggregation).
    """
    if not (0 <= client_id < num_clients):
        raise ValueError(f"client_id must be in [0, {num_clients - 1}], got {client_id}")

    iris = load_iris()
    X: np.ndarray = iris.data
    y: np.ndarray = iris.target

    X_train_all, X_test, y_train_all, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        stratify=y,
        random_state=random_state,
    )

    # Fit scaler on global training split for consistent feature scale across clients
    scaler = StandardScaler()
    X_train_all = scaler.fit_transform(X_train_all)
    X_test = scaler.transform(X_test)

    if num_clients == 1:
        return X_train_all, y_train_all, X_test, y_test

    skf = StratifiedKFold(n_splits=num_clients, shuffle=True, random_state=random_state)
    partitions = list(skf.split(X_train_all, y_train_all))
    _, client_idx = partitions[client_id]

    return X_train_all[client_idx], y_train_all[client_idx], X_test, y_test
