# Dataset sử dụng trong đồ án IE105 (Flower + OpenSSL TLS)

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


---
**Nhóm thực hiện (Nhóm 10 — IE105 — GVHD: PGS.TS. Nguyễn Tấn Cầm):** Ngô Gia Thịnh (24521687 - Trưởng nhóm), Võ Đình Tân (24521588), Châu Phước Thọ (24521714), Trần Minh Thuận (24521746).
