# ĐỀ CƯƠNG & TÓM TẮT BÁO CÁO ĐỒ ÁN MÔN HỌC (50 TRANG)
## Môn học: Nhập môn bảo đảm An Toàn Thông Tin (IE105)

- **Đề tài:** Triển khai Giao tiếp An toàn trong Flower (Federated Learning) bằng OpenSSL
- **Giảng viên hướng dẫn:** PGS.TS. Nguyễn Tấn Cầm
- **Nhóm thực hiện:** Nhóm 10
  1. Ngô Gia Thịnh — MSSV: `24521687` (Trưởng nhóm — Thuyết trình Slide 1–6)
  2. Võ Đình Tân — MSSV: `24521588` (Thành viên — Thuyết trình Slide 7–12)
  3. Châu Phước Thọ — MSSV: `24521714` (Thành viên)
  4. Trần Minh Thuận — MSSV: `24521746` (Thành viên)
- **Tệp báo cáo hoàn chỉnh:** `Bao_Cao_Do_An_IE105_Flower_OpenSSL_TLS.docx` (**50 trang**, ~21.700 từ, 0 trang trống, chuẩn mẫu UIT, 9 hình 300 DPI, 17 bảng biểu, 12 tài liệu tham khảo IEEE, 3 phụ lục thực nghiệm) & bản PDF đồng bộ tại `NOP_BAI/Bao_Cao_Do_An_IE105_Flower_OpenSSL_TLS.pdf`.

---

## BẢN ĐỒ PHÂN BỐ 50 TRANG BÁO CÁO

| Phần / Chương | Trang | Nội dung chính & Hình/Bảng nổi bật |
| :--- | :---: | :--- |
| **Trang bìa & Phần mở đầu** | 1–6 | Bìa chuẩn UIT (P01); Mục lục tự động 3 cấp (P02–P03); Danh sách 9 Hình & 17 Bảng (P04); Bảng 1 — 24 Thuật ngữ & Từ viết tắt (P05); Tóm tắt TV, Abstract EN & Bảng 2 — Phân công Nhóm 10 (P06) |
| **Chương I. Tổng quan & Mô hình mối đe dọa** | 7–12 | Đặt vấn đề FL/Flower, công thức FedAvg, Bảng 3–6 (so sánh gRPC API vs SuperLink/SuperNode, mô hình Dolev-Yao & ma trận STRIDE, so sánh TLS vs VPN vs SSH) |
| **Chương II. Cơ sở lý thuyết Mật mã học & Bảo mật kênh truyền** | 13–19 | RSA-PSS, ECDHE X25519 (PFS), AEAD ChaCha20-Poly1305, SHA-256 & HKDF; Hạ tầng PKI & X.509v3 RFC 5280 (**Hình 1**, Bảng 7–8); Kiến trúc bắt tay 1-RTT & Record Layer TLS 1.3 (RFC 8446) |
| **Chương III. Thiết kế hệ thống giao tiếp an toàn cho Flower** | 20–24 | Kiến trúc tổng thể (**Hình 2**), lược đồ bắt tay 1-RTT (**Hình 3**), PKI 2 cấp & vòng đời 4 chứng chỉ (Bảng 9–10), cơ chế chống hạ cấp & thiết kế FL phân hoạch `StratifiedKFold` (Bảng 11) |
| **Chương IV. Triển khai hệ thống & Thực nghiệm đánh giá** | 25–35 | Môi trường thực nghiệm (`flwr 1.46.0`, `grpcio 1.86.0`, `OpenSSL 3.2.1`, `Wireshark 5.0.0`, Bảng 12); Sinh chứng chỉ & mã nguồn TLS; 4 bộ thực nghiệm đầy đủ (**Hình 4–8**, Bảng 13–17) gồm giải phẫu byte gói `#81` vs `#98` & thống kê TShark `io,phs` |
| **Chương V. Kết luận & Hướng phát triển** | 36–37 | Tổng kết kết quả đạt được, đánh giá ưu/nhược điểm (1-way TLS vs mTLS), lộ trình phát triển mTLS + SuperNode Auth + DP + SecAgg (**Hình 9**) |
| **Nguồn tham khảo** | 38 | 12 tài liệu chuẩn IEEE (McMahan 2017, RFC 8446, RFC 5280, RFC 6125, RFC 7748, RFC 8439, Flower Docs, OpenSSL 3.2, Deep Leakage from Gradients...) |
| **Phụ lục A** | 39–40 | Trích xuất cấu trúc thực tế của 4 chứng chỉ X.509v3 (`openssl x509 -text -certopt no_pubkey,no_sigdump`) |
| **Phụ lục B** | 41–43 | Nhật ký kiểm thử thực nghiệm gốc (`evidence/test1..test4` + tóm tắt gói tin TShark) |
| **Phụ lục C** | 44–50 | Mã nguồn cốt lõi (`src/dataset.py`, `src/model.py`, `src/server.py`, `src/client.py`) và hướng dẫn tái lập trên Windows PowerShell |

---

## CHƯƠNG I: TỔNG QUAN VÀ MÔ HÌNH MỐI ĐE DỌA (Trang 7–12)

### 1.1. Đặt vấn đề & Học liên kết (Federated Learning)
- **Học liên kết (Federated Learning – FL)** cho phép nhiều máy khách (Clients) cùng huấn luyện một mô hình toàn cục dưới sự điều phối của Server mà **không gửi dữ liệu thô** ra khỏi thiết bị. Ở mỗi vòng $t$, Server tổng hợp trọng số theo thuật toán **FedAvg**:
  $$w^{(t+1)} = \sum_{k=1}^{K} \frac{n_k}{N} w_k^{(t+1)}$$
- **Flower (`flwr 1.46.0`)** là framework nguồn mở phổ biến cho FL, hỗ trợ nhiều thư viện ML (`scikit-learn`, `PyTorch`, `TensorFlow`), cung cấp hai mô hình giao tiếp: Python gRPC API trực tiếp (`start_server`/`start_client` trên `grpcio 1.86.0`) và kiến trúc Deployment mới (`flower-superlink`/`flower-supernode` trên HTTP/TLS cổng 8000).

### 1.2. Mô hình mối đe dọa (Dolev-Yao & STRIDE)
Ở chế độ mặc định (`insecure` / No-TLS), kênh truyền gRPC/HTTP2 giữa Client và Server truyền hoàn toàn ở dạng **văn bản rõ (plaintext)**:
1. **Spoofing (Giả mạo máy chủ):** Kẻ tấn công dựng Rogue Server thu thập trọng số và metrics.
2. **Tampering (Sửa đổi trên đường truyền – MITM):** Chặn sửa trọng số (`coef_`, `intercept_`) để đầu độc mô hình toàn cục.
3. **Information Disclosure (Nghe lén – Eavesdropping):** Bắt gói tin đọc nguyên văn đường dẫn gRPC, metrics nhạy cảm và trọng số (tiền đề cho tấn công Gradient Inversion / Model Extraction).
4. **Downgrade Attack (Tấn công hạ cấp):** Ép kết nối quay về chế độ không mã hóa.

### 1.3. Mục tiêu và Phạm vi bảo vệ
Đồ án triển khai **Server-side TLS (1-way TLS)** bằng **OpenSSL 3.2.1** cho Flower nhằm đảm bảo 3 thuộc tính cốt lõi (**CIA + Authentication**): **Tính bí mật (Confidentiality)**, **Tính toàn vẹn (Integrity)** và **Xác thực máy chủ (Server Authentication)** qua chuỗi X.509v3 + kiểm tra `SAN` & `EKU`. Đồng thời phân tích rõ giới hạn phạm vi của 1-way TLS so với mTLS và giải pháp bảo vệ tầng mô hình (DP/SecAgg).

---

## CHƯƠNG II: CƠ SỞ LÝ THUYẾT MẬT MÃ HỌC VÀ BẢO MẬT KÊNH TRUYỀN (Trang 13–19)

### 2.1. Các nguyên thủy mật mã học cốt lõi
- **Chữ ký số RSA-PSS + SHA-256 (PKCS#1 v2.1):** Ký chứng chỉ X.509v3 và chứng minh quyền sở hữu Private Key trong `CertificateVerify`.
- **Trao đổi khóa ECDHE trên đường cong X25519 (RFC 7748):** Đảm bảo tính bí mật hoàn hảo về phía trước (**Perfect Forward Secrecy – PFS**) với kích thước khóa 253-bit, kháng tấn công kênh kề thời gian.
- **Mã hóa xác thực AEAD ChaCha20-Poly1305 (RFC 8439):** Mã hóa dòng tốc độ cao trên CPU phổ thông kết hợp thẻ xác thực Poly1305 128-bit bảo vệ đồng thời bí mật và toàn vẹn.
- **Hàm băm SHA-256 & Hàm dẫn xuất khóa HKDF (RFC 5869):** Sinh bộ khóa phiên phân tầng (`Handshake Traffic Secret`, `Application Traffic Secret`) trong TLS 1.3.

### 2.2. Hạ tầng khóa công khai (PKI) và X.509v3 (RFC 5280)
- **Root CA tự ký (RSA 4096-bit, SHA-256, 10 năm):** `Basic Constraints = critical, CA:TRUE, pathlen:0`, `Key Usage = critical, keyCertSign, cRLSign`.
- **Chứng chỉ thực thể cuối Server (RSA 2048-bit, 365 ngày):** `Basic Constraints = critical, CA:FALSE`, `Key Usage = critical, digitalSignature, keyEncipherment`, `Extended Key Usage = serverAuth`, và **`Subject Alternative Name (SAN)`** chứa `DNS:localhost, IP:127.0.0.1` (bắt buộc theo RFC 6125 và gRPC/BoringSSL).
- Minh họa chi tiết tại **Hình 1** (`evidence/figures/fig7_pki_chain_detail.png`).

### 2.3. Giao thức TLS 1.3 (RFC 8446)
- Rút gọn bắt tay xuống **1-RTT**, loại bỏ toàn bộ thuật toán mật mã yếu (RSA key transport, CBC, RC4, SHA-1).
- Ngay sau `ServerHello`, toàn bộ các thông điệp tiếp theo (`EncryptedExtensions`, `Certificate`, `CertificateVerify`, `Finished`) được mã hóa bằng `Handshake Traffic Key` — do đó trên Wireshark chỉ hiển thị là `Application Data`, ẩn danh tính chứng chỉ Server trước kẻ nghe lén.

---

## CHƯƠNG III: THIẾT KẾ HỆ THỐNG GIAO TIẾP AN TOÀN CHO FLOWER (Trang 20–24)

- **Kiến trúc tổng thể (Hình 2 — `fig1_architecture.png`):** 1 Flower Server + 2 Flower Clients huấn luyện `LogisticRegression` trên tập dữ liệu **Iris** (150 mẫu, 4 đặc trưng, 3 lớp), chia tập train bằng `StratifiedKFold`, giao tiếp gRPC/HTTP2 bọc TLS 1.3.
- **Lược đồ bắt tay 1-RTT & xác thực (Hình 3 — `fig2_tls13_handshake.png`):** Client xác minh chuỗi tin cậy với `ca.crt`, kiểm tra `EKU = serverAuth` và đối chiếu `SAN` trước khi gửi tham số FL.
- **Chính sách 4 bộ chứng chỉ OpenSSL (Bảng 9–10):**
  1. `ca.crt` / `ca.key`: Root CA tin cậy nội bộ.
  2. `server.crt` / `server.key`: Chứng chỉ hợp lệ cho Flower Server (`SAN = DNS:localhost, IP:127.0.0.1`).
  3. `fake_ca.crt` / `fake_ca.key`: CA giả mạo độc lập (Test 2a).
  4. `server_bad_san.crt` / `server_bad_san.key`: Do **Root CA thật ký** nhưng `SAN = DNS:wrong-domain.local` (Test 2c).
- **Cơ chế chống hạ cấp & vệ sinh khóa bí mật:** Server `--tls` từ chối kết nối plaintext; `.gitignore` và trình đóng gói `scripts/package_submission.py` tự động loại trừ tuyệt đối `*.key`, `*.srl`, `*.csr`.

---

## CHƯƠNG IV: TRIỂN KHAI HỆ THỐNG VÀ THỰC NGHIỆM ĐÁNH GIÁ (Trang 25–35)

### 4.1. Môi trường thực nghiệm (Bảng 12)
| Thành phần | Phiên bản / Cấu hình thực tế |
| :--- | :--- |
| Hệ điều hành | Windows (64-bit) |
| Python | 3.14.6 (`.venv`) |
| Flower (`flwr`) | 1.46.0 |
| gRPC (`grpcio`) | 1.86.0 |
| Thư viện ML | `scikit-learn 1.10.0`, `numpy 2.5.5` |
| OpenSSL | OpenSSL 3.2.1 (30 Jan 2024) |
| Phân tích gói tin | Wireshark / TShark 5.0.0 + Npcap (`Adapter for loopback traffic capture`) |

### 4.2. Thực nghiệm 1 — Xác minh PKI & Bắt tay TLS 1.3 (`openssl s_client`) — Hình 4 (`fig3_openssl_pki.png`)
- `openssl verify -CAfile certs/ca.crt certs/server.crt` → **`certs/server.crt: OK`**; SHA-256 Public Key khớp tuyệt đối giữa `server.crt` và `server.key`.
- `openssl s_client -connect 127.0.0.1:8080 -servername localhost -CAfile certs/ca.crt`:
  - Giao thức: **`TLSv1.3`**, Cipher Suite: **`TLS_CHACHA20_POLY1305_SHA256`**.
  - Khóa tạm PFS: **`X25519, 253 bits`**; Chữ ký xác thực: **`RSA-PSS` + `SHA256`**.
  - Kết quả: **`Verification: OK`**, **`Verify return code: 0 (ok)`**.

### 4.3. Thực nghiệm 2 — 4 Kịch bản kiểm thử âm tính — Hình 5 (`fig4_negative_tests.png`)
| Kịch bản | Cấu hình thử nghiệm | Kết quả thực tế (`evidence/`) | Đánh giá |
| :--- | :--- | :--- | :---: |
| **Test 2a – Sai CA tin cậy** | Server `--tls`, Client `--tls --ca-cert certs/fake_ca.crt` | `StatusCode.UNAVAILABLE`: `CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate` | **ĐẠT** |
| **Test 2b – Thiếu CA tự ký** | Server `--tls`, Client `--tls --ca-cert none` | `StatusCode.UNAVAILABLE`: `CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate` | **ĐẠT** |
| **Test 2c – Sai SAN** | Server `--tls --cert certs/server_bad_san.crt`, Client `127.0.0.1:8080` | `StatusCode.UNAVAILABLE`: `UNAUTHENTICATED: Hostname Verification Check failed.` | **ĐẠT** |
| **Test 2d – Hạ cấp Plaintext** | Server `--tls`, Client No-TLS (`insecure=True`) | `StatusCode.UNAVAILABLE`: `End of TCP stream` | **ĐẠT** |

### 4.4. Thực nghiệm 3 — Phân tích gói tin Wireshark & Giải phẫu Byte — Hình 6 (`fig5_wireshark_comparison.png`) & Hình 7 (`fig8_pcap_traffic_stats.png`)
- **No-TLS (`evidence/no_tls_capture.pcapng`):** Tổng **193 khung TCP (60.692 bytes)**. Giải mã HTTP/2 lộ rõ đường dẫn `/flwr.proto.FlowerService/Join`. Giải phẫu **Gói `#81` (175 bytes)** cho thấy nguyên văn chuỗi ASCII `CLIENT_0_SECRET_METRICS_DEMO` cùng số thực IEEE 754 `de dd dd dd dd dd ed 3f` (`accuracy = 0.9333333333333333`) xuất hiện rõ ở **6 gói tin**.
- **TLS 1.3 (`evidence/tls_capture.pcapng`):** Tổng **202 khung TCP (68.020 bytes)** (tăng 9 gói / +7.328 bytes do bắt tay TLS 1.3 & chứng chỉ X.509v3). Bắt tay `Client Hello` → `Server Hello` → `Change Cipher Spec`, sau đó toàn bộ payload (như **Gói `#98`**, 214 bytes) là bản mã `TLSv1.3 Application Data` phân bố ngẫu nhiên. Tìm kiếm `CLIENT_0_SECRET_METRICS_DEMO` trả về **0 gói tin**.

### 4.5. Thực nghiệm 4 — Benchmark Hiệu năng & Độ chính xác (3 lượt × 5 vòng) — Hình 8 (`fig6_benchmark_chart.png`)
| Lần chạy | Chế độ | Số vòng | Accuracy cuối | Thời gian (s) |
| :--- | :--- | :---: | :---: | :---: |
| Run #1 | No-TLS / TLS | 5 | 93.33% / 93.33% | 4.2182 / 4.0468 |
| Run #2 | No-TLS / TLS | 5 | 93.33% / 93.33% | 4.0082 / 3.9952 |
| Run #3 | No-TLS / TLS | 5 | 93.33% / 93.33% | 3.9158 / 3.8299 |
| **Trung bình** | **No-TLS vs TLS** | **5** | **93.33% vs 93.33%** | **4.0474 s vs 3.9573 s** |

- **Kết luận hiệu năng:** Độ chính xác giữ nguyên **93.33%**; chênh lệch thời gian trung bình là `-90.1 ms` (`-2.23%`), nhỏ hơn dao động lập lịch tiến trình OS — bật TLS 1.3 hầu như không gây tổn thất hiệu năng.

---

## CHƯƠNG V: KẾT LUẬN & HƯỚNG PHÁT TRIỂN (Trang 36–37)

- Hoàn thành đầy đủ 4 mục tiêu đề ra và chứng minh bằng thực nghiệm định lượng + bắt gói tin thực tế.
- **Lộ trình phát triển (Hình 9 — `fig9_security_roadmap.png`):**
  1. Nâng cấp **Mutual TLS (mTLS)** hoặc **Flower SuperNode Authentication (ECDSA)** để xác thực hai chiều Client–Server.
  2. Bổ sung **CRL/OCSP** và tự động xoay vòng chứng chỉ ngắn hạn.
  3. Kết hợp **Differential Privacy (DP)** và **Secure Aggregation (SecAgg)** để bảo vệ quyền riêng tư ở tầng mô hình trước máy chủ "trung thực nhưng tò mò" (Honest-but-Curious).

---

## CÂU HỎI PHẢN BIỆN THƯỜNG GẶP KHI BẢO VỆ ĐỒ ÁN (Q&A)

1. **Tại sao bắt buộc phải có `SAN` (Subject Alternative Name) trong `server.crt` dù đã điền `CN=localhost`?**
   - *Trả lời:* Theo RFC 2818/6125 và chuẩn TLS hiện đại (gRPC/BoringSSL, trình duyệt), trường `CN` đã bị loại bỏ cho việc khớp tên miền. Minh chứng trực tiếp ở **Test 2c**: dù `server_bad_san.crt` được ký bởi chính Root CA thật, gRPC vẫn báo `Hostname Verification Check failed` khi `SAN` không khớp `127.0.0.1` / `localhost`.
2. **Tại sao khi bắt gói tin TLS 1.3 trên Wireshark lại không thấy gói `Certificate` rõ như TLS 1.2?**
   - *Trả lời:* Đây là cải tiến bảo mật của TLS 1.3 (RFC 8446): ngay sau `Server Hello`, hai bên đã thiết lập khóa tạm (từ X25519) và **mã hóa toàn bộ thông điệp `Certificate`** bên trong `Application Data` để kẻ nghe lén không biết được chứng chỉ/tên tổ chức của Server.
3. **1-way TLS đã đủ chống mọi cuộc tấn công trong Federated Learning chưa?**
   - *Trả lời:* Chưa. 1-way TLS chỉ bảo vệ **kênh truyền** và **xác thực Server**. Nếu kẻ tấn công giả danh làm một Client hợp lệ để gửi trọng số độc hại (Model Poisoning), hệ thống cần bổ sung **mTLS / SuperNode Authentication** (xác thực Client) và các thuật toán tổng hợp bền vững / Differential Privacy.
4. **Tại sao trong `server.py` phải truyền cả `ca.crt` vào `certificates=(ca, cert, key)` nếu đây là 1-way TLS?**
   - *Trả lời:* Theo định nghĩa API của Flower (`flwr.server.start_server`), tham số `certificates` yêu cầu tuple 3 phần tử `(root_cert, server_cert, server_key)`. Tuy nhiên bên dưới Flower không bật `require_client_auth=True` cho gRPC server, nên về bản chất mật mã học kết nối vẫn là **Server-side TLS (1-way TLS)** (điều này cũng được kiểm chứng trong log `openssl s_client`: dòng `No client certificate CA names sent`).
