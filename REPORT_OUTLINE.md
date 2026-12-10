# BÁO CÁO ĐỒ ÁN MÔN HỌC: NHẬP MÔN BẢO ĐẢM AN TOÀN THÔNG TIN (IE105)

## Đề tài: Triển khai Giao tiếp An toàn trong Flower (Federated Learning) bằng OpenSSL

- **Môn học:** Nhập môn bảo đảm An Toàn Thông Tin (IE105)
- **Giảng viên hướng dẫn:** PGS.TS. Nguyễn Tấn Cầm
- **Nhóm thực hiện:** Nhóm 10
  1. Ngô Gia Thịnh — MSSV: `24521687` (Trưởng nhóm)
  2. Võ Đình Tân — MSSV: `24521588` (Thành viên)
  3. Châu Phước Thọ — MSSV: `24521714` (Thành viên)
  4. Trần Minh Thuận — MSSV: `24521746` (Thành viên)

---

## CHƯƠNG 1: TỔNG QUAN

### 1.1. Giới thiệu Học liên kết (Federated Learning) và Framework Flower
- **Học liên kết (Federated Learning – FL)** là mô hình học máy phân tán cho phép nhiều thiết bị/tổ chức (Clients) cùng huấn luyện một mô hình toàn cục dưới sự điều phối của máy chủ trung tâm (Server) mà **không cần gửi dữ liệu thô** ra khỏi thiết bị cục bộ. Thay vào đó, Client chỉ gửi cập nhật tham số/trọng số mô hình (`coef_`, `intercept_`, gradients) và chỉ số đánh giá (metrics) lên Server để tổng hợp (ví dụ bằng thuật toán **FedAvg**).
- **Flower (`flwr`)** là framework nguồn mở phổ biến cho Federated Learning, hỗ trợ nhiều thư viện ML (`scikit-learn`, `PyTorch`, `TensorFlow`) và sử dụng kiến trúc giao tiếp mạng (gRPC/HTTP2 trong Python API trực tiếp và HTTP/TLS trong kiến trúc Deployment `SuperLink`/`SuperNode`).

### 1.2. Đặt vấn đề & Mô hình mối đe dọa (Threat Model)
Mặc dù FL giữ dữ liệu thô tại cục bộ, **kênh truyền mạng giữa Client và Server** ở chế độ phát triển mặc định (`insecure` / No-TLS) truyền dữ liệu ở dạng **văn bản rõ (plaintext)**, dẫn đến các nguy cơ an ninh thông tin nghiêm trọng:
1. **Nghe lén (Eavesdropping / Sniffing):** Kẻ tấn công nằm trên đường truyền có thể bắt gói tin để đọc trọng số mô hình, metadata gRPC và các chỉ số nhạy cảm (metrics), từ đó thực hiện tấn công suy ngược dữ liệu (Gradient Inversion / Model Extraction).
2. **Tấn công xen giữa (Man-in-the-Middle – MITM Tampering):** Kẻ tấn công chặn và sửa đổi trọng số mô hình trên đường truyền nhằm làm sai lệch hoặc đầu độc mô hình toàn cục.
3. **Giả mạo máy chủ (Rogue Server / Spoofing):** Client không xác thực danh tính Server nên có thể kết nối nhầm tới một máy chủ giả mạo do kẻ tấn công dựng lên để thu thập trọng số mô hình.

### 1.3. Mục tiêu và Phạm vi bảo vệ
Đồ án triển khai **Server-side TLS (1-way TLS)** bằng **OpenSSL** cho Flower nhằm đảm bảo 3 thuộc tính cốt lõi trong mô hình **CIA + Authentication**:
- **Tính bí mật (Confidentiality):** Toàn bộ lưu lượng gRPC/HTTP2 (trọng số, metrics, metadata) được mã hóa bằng thuật toán AEAD trong **TLS 1.3**.
- **Tính toàn vẹn (Integrity):** Phát hiện và loại bỏ mọi sửa đổi gói tin trên đường truyền thông qua thẻ xác thực (authentication tag) của AEAD.
- **Xác thực máy chủ (Server Authentication):** Client chỉ kết nối khi xác minh thành công chuỗi chứng chỉ X.509v3 do Root CA tin cậy cấp, đúng mục đích `serverAuth`, còn thời hạn và khớp tên miền/IP trong trường `SAN`.

*(Phạm vi giới hạn: 1-way TLS chưa xác thực danh tính Client ở tầng vận chuyển và chưa chống tấn công đầu độc từ Client hợp lệ — các nội dung này được phân tích ở Chương 4 phần Hướng phát triển.)*

---

## CHƯƠNG 2: CƠ SỞ LÝ THUYẾT

### 2.1. Hạ tầng khóa công khai (PKI), CA và Chứng chỉ số X.509v3
- **PKI (Public Key Infrastructure)** là hệ thống quản lý việc tạo, phân phối, xác minh và thu hồi chứng chỉ số dựa trên mật mã khóa công khai (RSA/ECDSA).
- **Certificate Authority (CA):** Thực thể tin cậy đứng ra ký xác nhận ràng buộc giữa danh tính (Subject) và khóa công khai (Public Key). Trong môi trường nghiên cứu/nội bộ, đồ án xây dựng một **Self-signed Root CA** với khóa RSA 4096-bit.
- **Các trường mở rộng quan trọng của chứng chỉ X.509v3:**
  - `Basic Constraints`: Phân biệt chứng chỉ CA (`CA:TRUE, pathlen:0`) với chứng chỉ thực thể cuối (`CA:FALSE`). `pathlen:0` ngăn chặn việc tạo Intermediate CA trái phép.
  - `Key Usage`: Giới hạn mục đích khóa (`keyCertSign, cRLSign` cho Root CA; `digitalSignature, keyEncipherment` cho Server).
  - `Extended Key Usage (EKU)`: Chỉ định rõ `TLS Web Server Authentication` (`serverAuth`).
  - `Subject Alternative Name (SAN)`: Chứa danh sách tên miền/IP hợp lệ (`DNS:localhost`, `IP:127.0.0.1`). Theo chuẩn RFC 2818/RFC 6125 và yêu cầu bắt buộc của gRPC hiện đại, việc xác thực danh tính máy chủ dựa trên `SAN`, không chỉ dựa vào `Common Name (CN)`.

### 2.2. Giao thức TLS 1.3 (RFC 8446)
So với TLS 1.2, **TLS 1.3** loại bỏ các thuật toán mật mã yếu, rút gọn bắt tay xuống **1-RTT** và tăng cường quyền riêng tư:
1. **ClientHello:** Client gửi danh sách Cipher Suite TLS 1.3, tiện ích mở rộng SNI (`servername`) và chia sẻ khóa công khai tạm thời (ví dụ **X25519** cho trao đổi khóa **ECDHE** nhằm đảm bảo tính bí mật hoàn hảo về phía trước – **Perfect Forward Secrecy / PFS**).
2. **ServerHello:** Server chọn Cipher Suite (trong thực nghiệm là **`TLS_CHACHA20_POLY1305_SHA256`**) và gửi khóa chia sẻ X25519 của mình. Hai bên tính ngay khóa phiên mã hóa bước bắt tay.
3. **Encrypted Extensions, Certificate, CertificateVerify & Finished:** Khác với TLS 1.2 (gửi chứng chỉ ở dạng rõ), **TLS 1.3 mã hóa toàn bộ thông điệp `Certificate` ngay sau `ServerHello`** (hiển thị trên Wireshark là `Application Data`), giúp ẩn danh tính chứng chỉ Server trước kẻ nghe lén. Server ký bằng khóa riêng (**RSA-PSS + SHA-256**) để chứng minh sở hữu Private Key.
4. **Application Data:** Sau khi bắt tay hoàn tất, toàn bộ dữ liệu ứng dụng (gRPC/HTTP2) được mã hóa đối xứng bằng AEAD (đồng thời đảm bảo Confidentiality + Integrity).

### 2.3. Công cụ OpenSSL và Kiến trúc giao tiếp của Flower
- **OpenSSL (3.2.1):** Bộ công cụ dòng lệnh và thư viện mật mã chuẩn công nghiệp dùng để sinh khóa (`genrsa`), tạo yêu cầu chứng chỉ (`req`), ký chứng chỉ X.509v3 (`x509`), kiểm tra chuỗi tin cậy (`verify`) và kiểm thử bắt tay TLS (`s_client`).
- **Giao tiếp trong Flower (`flwr 1.46.0`):**
  - *Python gRPC API (`fl.server.start_server` / `fl.client.start_client`):* Giao tiếp trực tiếp qua gRPC/HTTP2 (`grpcio 1.86.0`), nhận trực tiếp bộ chứng chỉ PEM (`certificates=(ca, cert, key)` ở Server và `root_certificates=ca` ở Client). Phù hợp triển khai nghiên cứu, minh họa trực tiếp gói tin gRPC/HTTP2 vs TLS 1.3 trên Wireshark.
  - *Đối chiếu kiến trúc Deployment mới của Flower:* Từ `flwr >= 1.13` (và chuyển sang HTTP/TLS cổng `8000` ở các bản `1.37–1.46`), Flower khuyến nghị tách hạ tầng thành `flower-superlink` (bật TLS qua `--ssl-ca-certfile`, `--ssl-certfile`, `--ssl-keyfile`) và `flower-supernode` (xác thực qua `--root-certificates`). Nguyên lý PKI và chứng chỉ OpenSSL X.509v3 xây dựng trong đồ án hoàn toàn tương thích với cả hai kiến trúc này.

---

## CHƯƠNG 3: TRIỂN KHAI HỆ THỐNG

### 3.1. Kiến trúc hệ thống & Cấu trúc mã nguồn
Hệ thống gồm 1 Flower Server và 2 Flower Clients huấn luyện mô hình `LogisticRegression` (`scikit-learn`) trên tập dữ liệu **Iris** (150 mẫu, 4 đặc trưng, 3 lớp), chia tập train bằng `StratifiedKFold` để đảm bảo mỗi client có đủ cả 3 lớp, tổng hợp bằng chiến lược **FedAvg**.

- `certs/ca.cnf`, `certs/server.ext`, `certs/server_bad_san.ext`: File đặc tả cấu hình X.509v3.
- `scripts/generate_certs.ps1` & `scripts/generate_certs.sh`: Tự động hóa quy trình sinh & kiểm chứng toàn bộ chứng chỉ.
- `src/dataset.py`, `src/model.py`, `src/server.py`, `src/client.py`: Mã nguồn FL hỗ trợ bật/tắt `--tls`, tùy chọn đường dẫn `--cert`, `--key`, `--ca-cert`.
- `scripts/run_security_tests.ps1`: Script tự động hóa kiểm thử bảo mật & đo hiệu năng.

### 3.2. Quy trình tạo Root CA và cấp phát chứng chỉ bằng OpenSSL
1. **Tạo Root CA (RSA 4096-bit, SHA-256, 10 năm):**
   ```powershell
   openssl genrsa -out certs/ca.key 4096
   openssl req -x509 -new -nodes -key certs/ca.key -sha256 -days 3650 `
     -config certs/ca.cnf -extensions v3_ca -out certs/ca.crt
   ```
2. **Tạo khóa riêng & CSR cho Flower Server (RSA 2048-bit):**
   ```powershell
   openssl genrsa -out certs/server.key 2048
   openssl req -new -key certs/server.key -out certs/server.csr `
     -subj "/C=VN/ST=HCM/L=ThuDuc/O=UIT-IE105/OU=FlowerServer/CN=localhost"
   ```
3. **Ký chứng chỉ Server với SAN & EKU (`certs/server.ext`):**
   ```powershell
   openssl x509 -req -in certs/server.csr -CA certs/ca.crt -CAkey certs/ca.key `
     -CAcreateserial -out certs/server.crt -days 365 -sha256 -extfile certs/server.ext
   ```
4. **Tạo chứng chỉ phục vụ kiểm thử âm tính:**
   - `fake_ca.crt`: CA độc lập giả mạo (kiểm thử chống chứng chỉ không tin cậy).
   - `server_bad_san.crt`: Chứng chỉ do **chính Root CA thật ký**, nhưng `SAN = DNS:wrong-domain.local` (kiểm thử chống mạo danh tên miền).
5. **Kiểm chứng PKI trước khi tích hợp:**
   - `openssl verify -CAfile certs/ca.crt certs/server.crt` → **`certs/server.crt: OK`**.
   - So sánh SHA-256 Public Key giữa `server.crt` và `server.key` → **trùng khớp hoàn toàn**.
   - `openssl verify -CAfile certs/fake_ca.crt certs/server.crt` → **`error 20 at 0 depth lookup: unable to get local issuer certificate`** (từ chối đúng kỳ vọng).

### 3.3. Tích hợp TLS vào Flower Server & Client và Quản lý khóa an toàn
- **Phía Server (`src/server.py`):** Khi bật `--tls`, đọc 3 file dưới dạng bytes `(ca.crt, server.crt, server.key)` và truyền vào `fl.server.start_server(..., certificates=certificates)`.
- **Phía Client (`src/client.py`):**
  - Chế độ No-TLS: `fl.client.start_client(..., insecure=True)`.
  - Chế độ TLS: đọc `ca.crt` truyền vào `root_certificates` kèm `insecure=False`. Bắt ngoại lệ `grpc.RpcError` để ghi nhận chính xác mã lỗi và nguyên nhân từ chối.
- **Bảo vệ Private Key:** Khai báo `.gitignore` loại trừ `certs/*.key` và `certs/*.srl` nhằm tránh lộ khóa bí mật khi quản lý mã nguồn bằng Git.

---

## CHƯƠNG 4: THỰC NGHIỆM VÀ ĐÁNH GIÁ

### 4.1. Môi trường thử nghiệm
| Thành phần | Phiên bản / Cấu hình thực tế |
| :--- | :--- |
| Hệ điều hành | Windows (64-bit) |
| Python | 3.14.6 (`.venv`) |
| Flower (`flwr`) | 1.46.0 |
| gRPC (`grpcio`) | 1.86.0 |
| ML Libraries | `scikit-learn 1.10.0`, `numpy 2.5.5` |
| OpenSSL | OpenSSL 3.2.1 (30 Jan 2024) |
| Công cụ phân tích gói tin | Wireshark + Npcap (`Adapter for loopback traffic capture`) |

### 4.2. Kết quả Thực nghiệm 1 — Xác minh TLS 1.3 Handshake (`openssl s_client`)
Chạy lệnh:
```powershell
echo Q | openssl s_client -connect 127.0.0.1:8080 -servername localhost -CAfile certs/ca.crt
```
**Kết quả ghi nhận thực tế (`evidence/test1_openssl_s_client.log`):**
- Chuỗi chứng chỉ xác thực hợp lệ ở cả 2 cấp (`depth=1 CN=Flower-Root-CA`, `depth=0 CN=localhost`, `verify return:1`).
- **Giao thức:** `TLSv1.3`
- **Cipher Suite:** `TLS_CHACHA20_POLY1305_SHA256`
- **Trao đổi khóa tạm (PFS):** `Server Temp Key: X25519, 253 bits`
- **Chữ ký xác thực Server:** `Peer signature type: RSA-PSS`, `Peer signing digest: SHA256`
- **Trạng thái xác minh:** **`Verification: OK`** và **`Verify return code: 0 (ok)`**

*(Đính kèm ảnh chụp terminal thực thi lệnh `openssl s_client` và `openssl verify` vào báo cáo.)*

### 4.3. Kết quả Thực nghiệm 2 — Kiểm thử âm tính (4 kịch bản chống giả mạo & hạ cấp)

| Kịch bản | Cấu hình thử nghiệm | Kết quả thực tế (Log trong `evidence/`) | Đánh giá |
| :--- | :--- | :--- | :--- |
| **Test 2a – Sai CA tin cậy (MITM / Fake CA)** | Server `--tls` (`server.crt`), Client `--tls --ca-cert certs/fake_ca.crt` | Từ chối (`StatusCode.UNAVAILABLE`): `Tls handshake failed (TSI_PROTOCOL_FAILURE): ... CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate` | **ĐẠT** – Chống chứng chỉ không do CA tin cậy cấp |
| **Test 2b – Thiếu CA tự ký (System Store)** | Server `--tls`, Client `--tls --ca-cert none` (`root_certificates=None, insecure=False`) | Từ chối (`StatusCode.UNAVAILABLE`): `CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate` | **ĐẠT** – Không tự động tin cậy chứng chỉ tự ký |
| **Test 2c – Sai SAN / Hostname Mismatch** | Server `--tls --cert certs/server_bad_san.crt` (do Root CA thật ký, `SAN=wrong-domain.local`), Client kết nối `127.0.0.1:8080` | Từ chối (`StatusCode.UNAVAILABLE`): `Custom verification check failed with error: UNAUTHENTICATED: Hostname Verification Check failed.` | **ĐẠT** – Chống mạo danh tên miền/IP dù chứng chỉ do CA thật ký |
| **Test 2d – Hạ cấp giao thức (Plaintext → TLS)** | Server `--tls`, Client chạy No-TLS (`insecure=True`) | Từ chối (`StatusCode.UNAVAILABLE`): `End of TCP stream` (Server ngắt kết nối ngay khi không thấy TLS ClientHello) | **ĐẠT** – Không chấp nhận kết nối không mã hóa |

*(Đính kèm ảnh chụp log lỗi tương ứng từ `evidence/test2a_*.log` đến `evidence/test2d_*.log`.)*

### 4.4. Kết quả Thực nghiệm 3 — Phân tích gói tin trên Wireshark (No-TLS vs TLS 1.3)
- Bắt gói tin trên card **`Adapter for loopback traffic capture`**, bộ lọc `tcp.port == 8080`.
- **Chế độ No-TLS (Baseline):**
  - Giải mã giao thức *Decode As → HTTP2* cho thấy rõ đường dẫn gRPC (`/flwr.proto.FlowerService/Join`) và payload không mã hóa.
  - Tìm kiếm chuỗi (`Ctrl+F` → String → Packet bytes) với từ khóa **`CLIENT_0_SECRET_METRICS_DEMO`** hiển thị nguyên văn trong dữ liệu gói tin → **chứng minh rủi ro nghe lén (Eavesdropping)**.
- **Chế độ TLS 1.3:**
  - Hiển thị rõ quy trình bắt tay **`TLSv1.3`**: `Client Hello` → `Server Hello` + `Change Cipher Spec`, theo sau là toàn bộ các gói **`Application Data`** đã được mã hóa (bao gồm cả chứng chỉ Server và toàn bộ trọng số/metrics huấn luyện FL).
  - Tìm kiếm chuỗi **`CLIENT_0_SECRET_METRICS_DEMO`** trả về **0 gói tin** → **chứng minh đảm bảo tính bí mật (Confidentiality)**.

*(Đính kèm 2 ảnh chụp màn hình Wireshark đặt cạnh nhau: No-TLS lộ chuỗi plaintext vs TLS 1.3 toàn bộ là `Application Data`.)*

### 4.5. Kết quả Thực nghiệm 4 — Đánh giá hiệu năng & Độ chính xác (No-TLS vs TLS)
Thực nghiệm chạy lặp lại **3 lần** cho mỗi chế độ (**5 rounds/lần**, **2 clients**, tập Iris) ghi nhận từ `evidence/test4_benchmark.txt`:

| Lần chạy | Chế độ | Số vòng | Độ chính xác cuối (Accuracy) | Thời gian thực thi (s) |
| :--- | :--- | :---: | :---: | :---: |
| Run #1 | No-TLS | 5 | 93.33% | 4.2182 |
| Run #1 | TLS | 5 | 93.33% | 4.0468 |
| Run #2 | No-TLS | 5 | 93.33% | 4.0082 |
| Run #2 | TLS | 5 | 93.33% | 3.9952 |
| Run #3 | No-TLS | 5 | 93.33% | 3.9158 |
| Run #3 | TLS | 5 | 93.33% | 3.8299 |
| **Trung bình** | **No-TLS** | **5** | **93.33%** | **4.0474 s** |
| **Trung bình** | **TLS** | **5** | **93.33%** | **3.9573 s** |

- **Nhận xét:**
  1. **Độ chính xác (Accuracy):** Hoàn toàn giống nhau (**93.33%**) ở cả hai chế độ — lớp bảo mật TLS hoạt động trong suốt ở tầng vận chuyển, không ảnh hưởng tới thuật toán học máy.
  2. **Chi phí thời gian (Overhead):** Chênh lệch trung bình là `-90.1 ms` (`-2.23%`), tức chi phí mã hóa TLS 1.3 (vài mili-giây cho bắt tay X25519 + mã hóa ChaCha20-Poly1305) **nhỏ hơn cả dao động tự nhiên của bộ lập lịch tiến trình hệ điều hành**. Do đó, bật TLS gần như **không gây suy giảm hiệu năng đáng kể** trong thực tế.

### 4.6. Đánh giá ưu điểm, hạn chế và hướng phát triển
- **Ưu điểm:**
  - Bảo vệ toàn diện kênh truyền Client–Server theo chuẩn TLS 1.3 hiện đại (PFS với X25519, AEAD ChaCha20-Poly1305, X.509v3 đầy đủ SAN & EKU).
  - Quy trình tạo chứng chỉ và kiểm thử được tự động hóa hoàn toàn, dễ tái lập.
  - Chi phí hiệu năng không đáng kể.
- **Hạn chế:**
  - Mới triển khai **1-way TLS (Server-side TLS)**: Client xác thực được Server, nhưng Server chưa xác thực danh tính Client bằng chứng chỉ số.
  - Chưa triển khai cơ chế thu hồi chứng chỉ (CRL / OCSP) và xoay vòng khóa định kỳ (Key Rotation).
- **Hướng phát triển:**
  1. Nâng cấp lên **Mutual TLS (mTLS)** (thông qua reverse proxy Envoy/Nginx hoặc tùy biến `grpc.ssl_server_credentials(..., require_client_auth=True)`) hoặc triển khai kiến trúc **`flower-superlink` / `flower-supernode` kết hợp SuperNode Authentication (ECDSA)** để xác thực 2 chiều.
  2. Kết hợp thêm **Differential Privacy (DP)** và **Secure Aggregation (SecAgg)** để bảo vệ quyền riêng tư ở tầng dữ liệu/mô hình ngay cả khi Server bị xâm nhập (Honest-but-Curious Server).

---

## CHƯƠNG 5: KẾT LUẬN & TÀI LIỆU THAM KHẢO

### 5.1. Kết luận
Đồ án đã hoàn thành mục tiêu thiết kế, triển khai và kiểm chứng giao tiếp an toàn cho hệ thống Học liên kết Flower bằng OpenSSL TLS 1.3. Các kết quả thực nghiệm (từ `openssl verify`, `openssl s_client`, 4 kịch bản kiểm thử từ chối chứng chỉ/hạ cấp, phân tích gói tin Wireshark đến đo hiệu năng) đã chứng minh giải pháp ngăn chặn hiệu quả nghe lén, giả mạo máy chủ và sửa đổi trên đường truyền với chi phí hiệu năng gần như bằng không.

### 5.2. Tài liệu tham khảo
1. Rescorla, E. (2018). *The Transport Layer Security (TLS) Protocol Version 1.3* (RFC 8446). IETF.
2. Cooper, D. et al. (2008). *Internet X.509 Public Key Infrastructure Certificate and Certificate Revocation List (CRL) Profile* (RFC 5280). IETF.
3. Flower Framework Documentation – *Enable TLS connections* & *Network Communication Reference*: https://flower.ai/docs/framework/how-to-enable-tls-connections.html
4. OpenSSL Project Documentation (OpenSSL 3.2): https://docs.openssl.org/3.2/
5. McMahan, B. et al. (2017). *Communication-Efficient Learning of Deep Networks from Decentralized Data* (FedAvg), AISTATS.

---

## PHỤ LỤC: CÂU HỎI PHẢN BIỆN THƯỜNG GẶP KHI BẢO VỆ ĐỒ ÁN

1. **Tại sao bắt buộc phải có `SAN` (Subject Alternative Name) trong `server.crt` dù đã điền `CN=localhost`?**
   - *Trả lời:* Theo RFC 2818/6125 và chuẩn TLS hiện đại (gRPC/BoringSSL, trình duyệt), trường `CN` đã bị loại bỏ cho việc khớp tên miền. Minh chứng trực tiếp ở **Test 2c**: dù `server_bad_san.crt` được ký bởi chính Root CA thật, gRPC vẫn báo `Hostname Verification Check failed` khi `SAN` không khớp `127.0.0.1` / `localhost`.
2. **Tại sao khi bắt gói tin TLS 1.3 trên Wireshark lại không thấy gói `Certificate` rõ như TLS 1.2?**
   - *Trả lời:* Đây là cải tiến bảo mật của TLS 1.3 (RFC 8446): ngay sau `Server Hello`, hai bên đã thiết lập khóa tạm (từ X25519) và **mã hóa toàn bộ thông điệp `Certificate`** bên trong `Application Data` để kẻ nghe lén không biết được chứng chỉ/tên tổ chức của Server.
3. **1-way TLS đã đủ chống mọi cuộc tấn công trong Federated Learning chưa?**
   - *Trả lời:* Chưa. 1-way TLS chỉ bảo vệ **kênh truyền** và **xác thực Server**. Nếu kẻ tấn công giả danh làm một Client hợp lệ để gửi trọng số độc hại (Model Poisoning), hệ thống cần bổ sung **mTLS / SuperNode Authentication** (xác thực Client) và các thuật toán tổng hợp bền vững / Differential Privacy.
4. **Tại sao trong `server.py` phải truyền cả `ca.crt` vào `certificates=(ca, cert, key)` nếu đây là 1-way TLS?**
   - *Trả lời:* Theo định nghĩa API của Flower (`flwr.server.start_server`), tham số `certificates` yêu cầu tuple 3 phần tử `(root_cert, server_cert, server_key)`. Tuy nhiên bên dưới Flower không bật `require_client_auth=True` cho gRPC server, nên về bản chất mật mã học kết nối vẫn là **Server-side TLS (1-way TLS)** (điều này cũng được kiểm chứng trong log `openssl s_client`: dòng `No client certificate CA names sent`).
