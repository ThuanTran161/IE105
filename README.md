# Triển khai Giao tiếp An toàn trong Flower (Federated Learning) bằng OpenSSL

- **Môn học:** Nhập môn bảo đảm An Toàn Thông Tin (IE105)
- **Giảng viên hướng dẫn:** PGS.TS. Nguyễn Tấn Cầm
- **Nhóm thực hiện:** Nhóm 10
  1. Ngô Gia Thịnh — MSSV: `24521687` (Trưởng nhóm)
  2. Võ Đình Tân — MSSV: `24521588` (Thành viên)
  3. Châu Phước Thọ — MSSV: `24521714` (Thành viên)
  4. Trần Minh Thuận — MSSV: `24521746` (Thành viên)
- **Công nghệ:** Python `3.14.6`, Flower (`flwr 1.46.0`), `grpcio 1.86.0`, `scikit-learn 1.10.0`, `numpy 2.5.5`, OpenSSL `3.2.1` (X.509v3 PKI), TLS 1.3, Wireshark/TShark `5.0.0` (Npcap Loopback)
- **Kiến trúc bảo mật:** Server-side TLS (1-way TLS) trên gRPC/HTTP2 với Hạ tầng khóa công khai tự ký (Self-signed Root CA, RSA 4096/2048, SHA-256, SAN, EKU `serverAuth`)

![Kiến trúc hệ thống giao tiếp an toàn trong Flower với OpenSSL TLS 1.3](evidence/figures/fig1_architecture.png)

---

## Tài liệu & Sản phẩm đồ án trong Repository

| Hạng mục | Tệp tin trong Repo | Mô tả |
|---|---|---|
| **Báo cáo Word (UIT)** | [`Bao_Cao_Do_An_IE105_Flower_OpenSSL_TLS.docx`](Bao_Cao_Do_An_IE105_Flower_OpenSSL_TLS.docx) | Báo cáo đồ án hoàn chỉnh (**50 trang**, ~21.700 từ, 0 trang trống, chuẩn mẫu UIT, 5 chương + 12 tài liệu tham khảo IEEE + 3 phụ lục thực tế, 9 hình 300 DPI, 17 bảng biểu, Mục lục tự động). |
| **Slide thuyết trình** | [`Slide_Bao_Cao_IE105_Flower_OpenSSL_TLS.pptx`](Slide_Bao_Cao_IE105_Flower_OpenSSL_TLS.pptx) | 12 slide 16:9 kèm Presenter Notes chi tiết dưới mỗi slide (chia 2 người thuyết trình Thịnh & Tân). |
| **Kịch bản thuyết trình PDF** | [`Kich_Ban_Thuyet_Trinh_Nhom10_IE105.pdf`](Kich_Ban_Thuyet_Trinh_Nhom10_IE105.pdf) | Bản cầm tay 12 trang (ảnh slide + lời dẫn + gợi ý Q&A). |
| **Video Demo (1080p)** | [`Demo_IE105_Nhom10_Flower_OpenSSL_TLS.mp4`](Demo_IE105_Nhom10_Flower_OpenSSL_TLS.mp4) | Video demo thực nghiệm Full HD 1080p có thuyết minh tiếng Việt & phụ đề. |
| **Dataset (CSV)** | [`dataset/`](dataset/) | Tập dữ liệu Iris xuất CSV (`full`, `client0`, `client1`, `test`). |
| **Bằng chứng & Wireshark** | [`evidence/`](evidence/) | Log kiểm thử + 2 file bắt gói thật (`no_tls_capture.pcapng`, `tls_capture.pcapng`) + **9 biểu đồ/hình minh chứng 300 DPI**. |

---

## 1. Cấu trúc thư mục dự án

```text
D:\IE105\
├── .gitignore                  # Loại trừ *.key, *.srl, *.csr, .venv/, __pycache__/
├── requirements.txt            # Thư viện Python (flwr, scikit-learn, numpy)
├── certs/                      # Cấu hình X.509v3 & chứng chỉ công khai sinh từ OpenSSL
│   ├── ca.cnf                  # Cấu hình Root CA (CA:TRUE, pathlen:0, keyCertSign)
│   ├── server.ext              # Extension Server chuẩn (SAN: localhost/127.0.0.1 + serverAuth)
│   ├── server_bad_san.ext      # Extension sai SAN (DNS:wrong-domain.local) để kiểm thử âm tính
│   └── *.crt                   # Chứng chỉ công khai (khóa *.key sinh cục bộ, KHÔNG commit)
├── scripts/
│   ├── generate_certs.ps1      # Sinh & kiểm chứng toàn bộ chứng chỉ (Windows PowerShell)
│   ├── generate_certs.sh       # Script tương đương cho Git Bash / Linux / macOS
│   ├── run_security_tests.ps1  # Tự động chạy bộ kiểm thử bảo mật & benchmark No-TLS vs TLS
│   ├── build_report_docx.py    # Bộ tổng hợp báo cáo Word 50 trang chuẩn mẫu UIT
│   ├── report_sections/        # 7 module nội dung báo cáo (front_matter, ch1..ch5, doc_helpers)
│   └── package_submission.py   # Tự động đóng gói NOP_BAI/ & kiểm duyệt 0 khóa bí mật
├── src/
│   ├── dataset.py              # Chia tập Iris theo StratifiedKFold cho các client
│   ├── model.py                # Khởi tạo & đồng bộ tham số LogisticRegression
│   ├── server.py               # Flower Server (hỗ trợ --tls, --cert, --key, --ca-cert)
│   └── client.py               # Flower Client (hỗ trợ --tls, --ca-cert, --client-id)
├── dataset/                    # Tập dữ liệu Iris xuất CSV (full, client0, client1, test)
├── evidence/                   # Lưu log kiểm thử, 2 file .pcapng thật & 9 hình minh chứng
└── REPORT_OUTLINE.md           # Đề cương & bản đồ chi tiết báo cáo 50 trang + Q&A bảo vệ
```

---

## 2. Cài đặt môi trường (Windows PowerShell)

```powershell
# 1. Khởi tạo & kích hoạt môi trường ảo (nếu giải nén từ gói nộp bài)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Cài đặt thư viện
pip install -r requirements.txt

# 3. Kiểm tra cài đặt thành công
python -c "import flwr, grpc, sklearn, numpy; print('flwr:', flwr.__version__, '| grpc:', grpc.__version__)"
```

> **Lưu ý về OpenSSL trên Windows:** Nếu `openssl` chưa nằm trong `PATH`, các script trong `scripts/` tự động nhận diện OpenSSL đi kèm **Git for Windows** (`C:\Program Files\Git\usr\bin\openssl.exe`). Để gõ tay lệnh `openssl` trong PowerShell, chạy thêm:
> ```powershell
> $env:Path += ";C:\Program Files\Git\usr\bin"
> openssl version
> ```

---

## 3. Bước 1 — Sinh & Kiểm chứng chứng chỉ số bằng OpenSSL

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\generate_certs.ps1
```

Script sẽ tự động tạo và kiểm chứng:
1. **Root CA** (`certs/ca.key`, `certs/ca.crt` — RSA 4096-bit, SHA-256, `CA:TRUE, pathlen:0`).
2. **Flower Server Certificate** (`certs/server.key`, `certs/server.crt` — RSA 2048-bit, `SAN: DNS:localhost, IP:127.0.0.1`, `EKU: serverAuth`).
3. **Fake Root CA** (`certs/fake_ca.crt`) — phục vụ kiểm thử từ chối CA giả mạo (Test 2a).
4. **Bad-SAN Server Certificate** (`certs/server_bad_san.crt`) — do chính Root CA ký nhưng `SAN: DNS:wrong-domain.local`, phục vụ kiểm thử sai tên miền (Test 2c).
5. Tự động chạy `openssl verify` và so sánh SHA-256 Public Key giữa `server.crt` và `server.key`.

---

## 4. Bước 2 — Chạy Flower thủ công (Demo 3 Terminal)

### Chế độ 1: No-TLS (Baseline — Không mã hóa)
- **Terminal 1 (Server):**
  ```powershell
  .\.venv\Scripts\python.exe -m src.server --rounds 3
  ```
- **Terminal 2 (Client 0):**
  ```powershell
  .\.venv\Scripts\python.exe -m src.client --client-id 0
  ```
- **Terminal 3 (Client 1):**
  ```powershell
  .\.venv\Scripts\python.exe -m src.client --client-id 1
  ```

### Chế độ 2: TLS (An toàn — Mã hóa bằng chứng chỉ OpenSSL)
- **Terminal 1 (Server):**
  ```powershell
  .\.venv\Scripts\python.exe -m src.server --rounds 3 --tls
  ```
- **Terminal 2 (Client 0):**
  ```powershell
  .\.venv\Scripts\python.exe -m src.client --client-id 0 --tls --ca-cert certs/ca.crt
  ```
- **Terminal 3 (Client 1):**
  ```powershell
  .\.venv\Scripts\python.exe -m src.client --client-id 1 --tls --ca-cert certs/ca.crt
  ```

---

## 5. Bước 3 — Chạy toàn bộ kịch bản kiểm thử bảo mật & Benchmark

### Chạy tự động (Test 1, Test 2a–2d, Test 4)
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_security_tests.ps1
```
Kết quả chi tiết được lưu tự động trong thư mục `evidence/`:
- `evidence/test1_openssl_s_client.log` — Xác minh bắt tay TLS 1.3 (`Verify return code: 0 (ok)`).
- `evidence/test2a_fake_ca.log` — Client từ chối khi dùng `fake_ca.crt`.
- `evidence/test2b_no_ca.log` — Client từ chối khi dùng System Trust Store (`--ca-cert none`).
- `evidence/test2c_bad_san.log` — Client từ chối chứng chỉ sai SAN (`server_bad_san.crt`).
- `evidence/test2d_plaintext_to_tls.log` — Server TLS từ chối Client plaintext (chống hạ cấp).
- `evidence/test4_benchmark.txt` — Bảng so sánh thời gian chạy và accuracy (No-TLS vs TLS).

### Chụp gói tin Wireshark (Test 3 — Thực hiện thủ công trên GUI)
1. Cài đặt **Wireshark** trên Windows (tích chọn **Npcap** kèm **`Support loopback traffic`**).
2. Chọn giao diện **`Adapter for loopback traffic capture`**, đặt Display Filter: `tcp.port == 8080`.
3. **Chế độ No-TLS:**
   - Chạy Server & 2 Clients không có `--tls`.
   - Chuột phải 1 gói TCP → **Decode As... → HTTP2**.
   - Nhấn `Ctrl+F` → chọn **String** + **Packet bytes** → tìm `CLIENT_0_SECRET_METRICS_DEMO` → thấy hiển thị nguyên văn (**plaintext**).
4. **Chế độ TLS:**
   - Xóa capture cũ, chạy Server & 2 Clients với `--tls`.
   - Quan sát các gói `TLSv1.3`: `Client Hello` → `Server Hello` + `Change Cipher Spec` → toàn bộ dữ liệu (bao gồm cả chứng chỉ và trọng số FL) đều là **`Application Data`** đã mã hóa.
   - Tìm chuỗi `CLIENT_0_SECRET_METRICS_DEMO` → **0 kết quả**.

---

## 6. Minh chứng kết quả thực nghiệm tiêu biểu

### Đối chứng gói tin thực tế trên Wireshark / TShark 5.0.0 (No-TLS vs TLS 1.3)
![So sánh Wireshark No-TLS vs TLS 1.3](evidence/figures/fig5_wireshark_comparison.png)

### Thống kê lưu lượng gói tin thực tế (`io,phs` & phân bố kích thước khung)
![Thống kê lưu lượng gói tin thực tế](evidence/figures/fig8_pcap_traffic_stats.png)

### So sánh hiệu năng & Độ chính xác mô hình (3 lượt × 5 vòng FedAvg)
![Benchmark hiệu năng và độ chính xác](evidence/figures/fig6_benchmark_chart.png)
