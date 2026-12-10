"""Export the Iris dataset and stratified Flower client splits to CSV for submission."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np
from sklearn.datasets import load_iris
from sklearn.model_selection import StratifiedKFold, train_test_split

DATASET_DIR = PROJECT_ROOT / "dataset"


def write_csv(path: Path, header: list[str], X: np.ndarray, y: np.ndarray, target_names: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for row, label in zip(X, y):
            writer.writerow([f"{v:.4f}" for v in row] + [int(label), target_names[int(label)]])


def main() -> None:
    DATASET_DIR.mkdir(parents=True, exist_ok=True)
    iris = load_iris()
    X, y = iris.data, iris.target
    feature_names = ["sepal_length_cm", "sepal_width_cm", "petal_length_cm", "petal_width_cm"]
    target_names = list(iris.target_names)
    header = feature_names + ["label", "species"]

    write_csv(DATASET_DIR / "iris_full.csv", header, X, y, target_names)

    X_train_all, X_test, y_train_all, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )
    write_csv(DATASET_DIR / "iris_test.csv", header, X_test, y_test, target_names)

    skf = StratifiedKFold(n_splits=2, shuffle=True, random_state=42)
    for client_id, (_, idx) in enumerate(skf.split(X_train_all, y_train_all)):
        write_csv(
            DATASET_DIR / f"iris_client{client_id}_train.csv",
            header,
            X_train_all[idx],
            y_train_all[idx],
            target_names,
        )

    readme = """# Dataset sử dụng trong đồ án IE105 (Flower + OpenSSL TLS)

## Nguồn dữ liệu
- **Tên tập dữ liệu:** Iris Flower Dataset (UCI Machine Learning Repository / `sklearn.datasets.load_iris`)
- **Tổng số mẫu:** 150 mẫu (4 đặc trưng số thực, 3 lớp cân bằng: `setosa`, `versicolor`, `virginica` — mỗi lớp 50 mẫu).

## Các tệp CSV đã xuất sẵn
1. `iris_full.csv` (150 mẫu): Toàn bộ tập dữ liệu Iris gốc.
2. `iris_client0_train.csv` (60 mẫu — 20 mẫu/lớp): Phân vùng huấn luyện cục bộ của Flower Client 0 (chia bằng `StratifiedKFold(n_splits=2, random_state=42)`).
3. `iris_client1_train.csv` (60 mẫu — 20 mẫu/lớp): Phân vùng huấn luyện cục bộ của Flower Client 1.
4. `iris_test.csv` (30 mẫu — 10 mẫu/lớp): Tập kiểm thử dùng để đánh giá mô hình toàn cục sau mỗi vòng `FedAvg`.

## Lưu ý
Mã nguồn (`src/dataset.py`) nạp trực tiếp tập Iris chuẩn từ `scikit-learn` với cùng hạt giống `random_state=42`, cho ra phân hoạch giống hệt các tệp CSV trong thư mục này.
"""
    (DATASET_DIR / "README_DATASET.md").write_text(readme, encoding="utf-8")
    print(f"Exported dataset CSVs cleanly to: {DATASET_DIR}")


if __name__ == "__main__":
    main()
