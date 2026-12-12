"""Chapter IV: Implementation, Security Verification, Byte-level Wireshark Analysis & Benchmark."""

from __future__ import annotations

from pathlib import Path
import docx
from .doc_helpers import (
    add_body_p,
    add_bullet,
    add_callout_box,
    add_code_block,
    add_figure,
    add_heading,
    add_styled_table,
)


def append_chapter4(doc: docx.Document, fig_dir: Path, project_root: Path) -> None:
    add_heading(doc, "CHƯƠNG IV. TRIỂN KHAI HỆ THỐNG VÀ THỰC NGHIỆM ĐÁNH GIÁ", level=1, page_break_before=True)
    add_body_p(
        doc,
        "Chương IV trình bày chi tiết quá trình hiện thực hóa kiến trúc đã thiết kế tại Chương III, từ việc cấu hình môi trường thực nghiệm, xây dựng kịch bản tự động hóa hạ tầng PKI bằng OpenSSL 3.2.1, lập trình ứng dụng Flower Server/Client hỗ trợ song song chế độ No-TLS và TLS 1.3, cho tới toàn bộ kết quả định tính và định lượng thu được từ chuỗi 4 nhóm thực nghiệm (7 kịch bản kiểm thử). Mọi dữ liệu, gói tin và con số phân tích trong chương này đều được trích xuất trực tiếp từ các tệp nhật ký (logs) và bản ghi mạng (.pcapng) thực thi trên máy thực nghiệm của Nhóm 10.",
    )

    # -------------------------------------------------------------------------
    # 1. Môi trường triển khai và Cấu trúc mã nguồn
    # -------------------------------------------------------------------------
    add_heading(doc, "1. Môi trường triển khai và Cấu trúc mã nguồn dự án", level=2)
    add_body_p(
        doc,
        "Toàn bộ quá trình cài đặt, sinh chứng chỉ, huấn luyện Học liên kết và bắt gói tin kiểm chứng được thực thi thống nhất trong môi trường cô lập Python Virtual Environment (.venv) trên hệ điều hành Windows nhằm bảo đảm tính tái lập tuyệt đối. Bảng 12 liệt kê đầy đủ phiên bản các thành phần phần mềm, thư viện và công cụ phân tích sử dụng trong đồ án.",
    )
    add_styled_table(
        doc,
        headers=["Thành phần / Công cụ", "Phiên bản thực tế", "Vai trò cụ thể trong hệ thống thực nghiệm"],
        rows=[
            ["Hệ điều hành & Shell", "Windows 11 (x64) / PowerShell", "Môi trường thực thi máy chủ, máy khách và kịch bản tự động hóa (.ps1)."],
            ["Python Runtime", "Python 3.14.6 (.venv cô lập)", "Môi trường chạy ứng dụng Flower Server/Client và script phân tích dữ liệu."],
            ["Flower Framework (flwr)", "1.46.0", "Khung Học liên kết cung cấp chiến lược FedAvg và API Server/Client trên gRPC."],
            ["gRPC & Protobuf (grpcio)", "1.86.0 (nhân BoringSSL)", "Tầng truyền tải HTTP/2 + TLS 1.3 thời gian thực giữa Flower Server và Client."],
            ["scikit-learn & NumPy", "1.10.0 / 2.5.5", "Tải/phân hoạch tập Iris (StratifiedKFold) và huấn luyện mô hình LogisticRegression."],
            ["OpenSSL CLI", "OpenSSL 3.2.1 (30 Jan 2024)", "Sinh khóa RSA 4096/2048, ký chứng chỉ X.509v3, chạy openssl verify và s_client."],
            ["Wireshark & TShark", "5.0.0 (kèm Npcap 1.80+)", "Bắt lưu lượng trực tiếp trên Npcap Loopback, giải mã HTTP/2/gRPC và thống kê io,phs."],
        ],
        caption="Bảng 12. Cấu hình môi trường phần mềm, thư viện và công cụ thực nghiệm.",
        col_widths=[4.0, 4.1, 7.9],
        font_pt=9.5,
    )
    add_body_p(
        doc,
        "Cấu trúc thư mục mã nguồn dự án (D:\\IE105) được tổ chức theo kiến trúc phân tách rõ ràng giữa mã nguồn ứng dụng (src/), hạ tầng chứng chỉ (certs/), kịch bản tự động hóa (scripts/), tập dữ liệu minh chứng (dataset/) và bằng chứng thực nghiệm (evidence/):",
    )
    add_code_block(
        doc,
        """D:\\IE105\\
├── certs\\
│   ├── ca.cnf                       # Cấu hình X.509v3 Root CA (CA:TRUE, pathlen:0)
│   ├── server.ext                   # X.509v3 Server (SAN: localhost, 127.0.0.1; EKU: serverAuth)
│   ├── server_bad_san.ext           # X.509v3 Bad-SAN (DNS: wrong-domain.local) cho Test 2c
│   ├── ca.crt / server.crt          # Chứng chỉ công khai (KHÔNG commit *.key, *.csr, *.srl)
│   └── fake_ca.crt / server_bad_san.crt
├── src\\
│   ├── dataset.py                   # Tải Iris, StandardScaler và phân hoạch StratifiedKFold
│   ├── model.py                     # Khởi tạo, đọc/nạp trọng số LogisticRegression
│   ├── server.py                    # Flower Server (FedAvg) hỗ trợ --tls / No-TLS
│   └── client.py                    # Flower Client xác thực CA, bắt lỗi grpc.RpcError
├── scripts\\
│   ├── generate_certs.ps1           # Tự động hóa sinh + xác minh 4 bộ chứng chỉ OpenSSL
│   ├── run_demo.ps1                 # Chạy nhanh 1 phiên FL (No-TLS hoặc TLS)
│   ├── run_security_tests.ps1       # Thực thi tự động Test 1, 2a–2d và Test 3a–3b (TShark)
│   ├── benchmark.ps1                # Đo hiệu năng xen kẽ 3 lần × 5 vòng (Test 4)
│   ├── generate_figures.py          # Sinh 9 biểu đồ/hình kỹ thuật độ phân giải cao (300 DPI)
│   ├── build_report_docx.py         # Tự động sinh báo cáo chuẩn UIT từ report_sections/
│   └── package_submission.py        # Đóng gói nộp bài + hậu kiểm 0 tệp *.key
├── dataset\\                         # iris_full.csv, client_0_train.csv, client_1_train.csv, global_test.csv
└── evidence\\                        # Logs Test 1–4, 2 tệp .pcapng gốc và 9 hình trong figures\\""",
        title="Cấu trúc tổ chức mã nguồn và tài nguyên thực nghiệm của đồ án",
        font_pt=8.4,
    )

    # -------------------------------------------------------------------------
    # 2. Triển khai PKI bằng OpenSSL 3.2.1
    # -------------------------------------------------------------------------
    add_heading(doc, "2. Triển khai Hạ tầng PKI tự động bằng OpenSSL 3.2.1", level=2)
    add_body_p(
        doc,
        "Thay vì gõ thủ công từng lệnh rời rạc dễ gây sai sót tham số mở rộng X.509v3, Nhóm 10 tách biệt toàn bộ chính sách chứng chỉ vào ba tệp cấu hình tường minh (certs/ca.cnf, certs/server.ext, certs/server_bad_san.ext) và đóng gói quy trình 5 bước vào kịch bản scripts/generate_certs.ps1. Dưới đây là nội dung cấu hình cốt lõi của Root CA và phần mở rộng chứng chỉ Server:",
    )
    add_code_block(
        doc,
        (project_root / "certs" / "ca.cnf").read_text(encoding="utf-8"),
        title="Tệp cấu hình certs/ca.cnf — Đặc tả Root CA (RSA 4096, pathlen:0)",
        font_pt=8.6,
    )
    add_code_block(
        doc,
        (project_root / "certs" / "server.ext").read_text(encoding="utf-8")
        + "\n# --- So sánh với certs/server_bad_san.ext (dùng cho Test 2c) ---\n"
        + (project_root / "certs" / "server_bad_san.ext").read_text(encoding="utf-8"),
        title="Tệp cấu hình certs/server.ext và certs/server_bad_san.ext — Đặc tả SAN & EKU",
        font_pt=8.6,
    )
    add_body_p(
        doc,
        "Kịch bản scripts/generate_certs.ps1 thực thi lần lượt 5 lệnh OpenSSL chuẩn hóa (genrsa, req -x509, req -new, x509 -req -extfile) và tự động chạy ngay 5 phép kiểm chứng nội bộ sau khi ký (xem tóm tắt các lệnh cốt lõi bên dưới):",
    )
    add_code_block(
        doc,
        """# 1. Sinh Root CA (RSA 4096-bit, tự ký SHA-256, 3650 ngày, X.509v3 CA:TRUE, pathlen:0)
openssl genrsa -out certs/ca.key 4096
openssl req -x509 -new -nodes -key certs/ca.key -sha256 -days 3650 `
        -config certs/ca.cnf -extensions v3_ca -out certs/ca.crt

# 2. Sinh cặp khóa Server (RSA 2048-bit) và yêu cầu ký CSR
openssl genrsa -out certs/server.key 2048
openssl req -new -key certs/server.key -out certs/server.csr `
        -subj "/C=VN/ST=HCM/L=ThuDuc/O=UIT-IE105/OU=FlowerServer/CN=localhost"

# 3. Ký Server CSR bằng Root CA kèm bắt buộc -extfile certs/server.ext (SAN + EKU)
openssl x509 -req -in certs/server.csr -CA certs/ca.crt -CAkey certs/ca.key `
        -CAcreateserial -out certs/server.crt -days 365 -sha256 -extfile certs/server.ext

# 4. Hậu kiểm chuỗi tin cậy và đối chiếu hàm băm khóa công khai (server.crt vs server.key)
openssl verify -CAfile certs/ca.crt certs/server.crt
openssl x509 -in certs/server.crt -pubkey -noout | openssl dgst -sha256
openssl pkey -in certs/server.key -pubout        | openssl dgst -sha256""",
        title="Các lệnh OpenSSL 3.2.1 cốt lõi trong scripts/generate_certs.ps1",
        font_pt=8.4,
    )
    add_body_p(
        doc,
        "Kết quả chạy thực tế cho thấy cả hai phép băm SHA-256 trên khóa công khai trích từ certs/server.crt và từ khóa bí mật certs/server.key trùng khớp 100%, xác nhận chứng chỉ và khóa riêng hợp thành một cặp hợp lệ. Đồng thời, phép thử âm tính nội bộ openssl verify -CAfile certs/fake_ca.crt certs/server.crt trả về mã lỗi khác 0 đúng kỳ vọng, còn certs/server_bad_san.crt xác minh hợp lệ dưới certs/ca.crt (do chính Root CA thật ký) nhưng mang SAN=DNS:wrong-domain.local để phục vụ Test 2c.",
    )

    # -------------------------------------------------------------------------
    # 3. Triển khai ứng dụng Flower Server và Client hỗ trợ TLS
    # -------------------------------------------------------------------------
    add_heading(doc, "3. Triển khai ứng dụng Flower Server và Client hỗ trợ TLS", level=2)

    add_heading(doc, "3.1. Mô-đun dữ liệu (src/dataset.py) và Mô hình học máy (src/model.py)", level=3)
    add_body_p(
        doc,
        "Mô-đun src/dataset.py cài đặt hàm load_client_data(client_id, num_clients, test_size=0.2, random_state=42) chịu trách nhiệm kiểm tra biên chỉ số client_id, tải bộ dữ liệu Iris từ sklearn.datasets.load_iris(), tách phân tầng 80/20, chuẩn hóa StandardScaler và chia tập huấn luyện thành num_clients phân vùng không chồng lấn bằng StratifiedKFold. Mô-đun src/model.py cung cấp bốn hàm gọn nhẹ create_model(), set_initial_params(), get_model_parameters() và set_model_parameters() để chuyển đổi hai chiều giữa đối tượng scikit-learn LogisticRegression và danh sách mảng NumPy [coef_, intercept_] theo giao diện NumPyClient của Flower.",
    )

    add_heading(doc, "3.2. Cài đặt Flower Server hỗ trợ nạp bộ ba chứng chỉ TLS (src/server.py)", level=3)
    add_body_p(
        doc,
        "Trong src/server.py, hàm load_tls_certificates(ca_cert_path, server_cert_path, server_key_path) kiểm tra sự tồn tại của từng tệp trước khi đọc nội dung nhị phân PEM (bytes) trả về bộ ba (ca_bytes, cert_bytes, key_bytes). Nếu người dùng kích hoạt cờ --tls, bộ ba này được truyền trực tiếp vào tham số certificates của fl.server.start_server(); ngược lại, certificates=None giữ nguyên chế độ No-TLS để so sánh đối chứng. Hàm weighted_average() tính trung bình độ chính xác toàn cục có trọng số theo số mẫu kiểm thử của từng Client và in ra màn hình sau mỗi vòng huấn luyện.",
    )
    add_code_block(
        doc,
        """def load_tls_certificates(
    ca_cert_path: Path, server_cert_path: Path, server_key_path: Path,
) -> tuple[bytes, bytes, bytes]:
    for label, path in (
        ("CA certificate", ca_cert_path),
        ("Server certificate", server_cert_path),
        ("Server private key", server_key_path),
    ):
        if not path.is_file():
            raise FileNotFoundError(f"{label} not found at: {path}")
    return (ca_cert_path.read_bytes(), server_cert_path.read_bytes(), server_key_path.read_bytes())

# Kích hoạt cổng gRPC bảo mật (TLS 1.3) hoặc cổng thường (Baseline)
certificates = load_tls_certificates(args.ca_cert, args.cert, args.key) if args.tls else None
history = fl.server.start_server(
    server_address=args.address,
    config=fl.server.ServerConfig(num_rounds=args.rounds),
    strategy=strategy,
    certificates=certificates,
)""",
        title="Đoạn mã tích hợp TLS 1.3 cốt lõi tại Flower Server (src/server.py)",
        font_pt=8.4,
    )

    add_heading(doc, "3.3. Cài đặt Flower Client xác thực chứng chỉ và bắt lỗi gRPC (src/client.py)", level=3)
    add_body_p(
        doc,
        "Tại src/client.py, lớp IrisClient kế thừa fl.client.NumPyClient triển khai các phương thức fit() và evaluate(), đồng thời gắn chuỗi nhận diện client_tag = f'CLIENT_{client_id}_SECRET_METRICS_DEMO' vào từ điển chỉ số gửi lên Server. Ở hàm main(), cơ chế lựa chọn chế độ bảo mật được thiết kế chặt chẽ: khi bật --tls, biến insecure được gán False; nếu --ca-cert trỏ tới đường dẫn tệp (mặc định certs/ca.crt), Client đọc nội dung PEM truyền vào root_certificates; nếu --ca-cert none, root_certificates=None buộc gRPC đối chiếu bằng kho tin cậy mặc định của hệ điều hành (phục vụ Test 2b). Mọi ngoại lệ grpc.RpcError đều được bắt tường minh để in mã trạng thái StatusCode, chi tiết lỗi BoringSSL và trả về mã thoát sys.exit(1) giúp kịch bản kiểm thử tự động nhận diện chính xác.",
    )
    add_styled_table(
        doc,
        headers=["Thành phần", "Tham số dòng lệnh (CLI Flag)", "Giá trị mặc định", "Chức năng & Tác động bảo mật"],
        rows=[
            ["Server", "--address", "127.0.0.1:8080", "Địa chỉ IP và cổng lắng nghe gRPC của Flower Server."],
            ["Server", "--rounds / --min-clients", "3 / 2", "Số vòng huấn luyện FedAvg và số Client tối thiểu mỗi vòng."],
            ["Server", "--tls", "False (tắt)", "Bật cổng gRPC mã hóa TLS 1.3 bằng bộ chứng chỉ OpenSSL."],
            ["Server", "--ca-cert / --cert / --key", "certs/ca.crt, server.crt, server.key", "Đường dẫn tệp chứng chỉ CA, chứng chỉ Server và khóa bí mật."],
            ["Client", "--client-id / --num-clients", "0 / 2", "Chỉ số phân vùng StratifiedKFold (0 hoặc 1) của Client."],
            ["Client", "--server-address", "127.0.0.1:8080", "Địa chỉ đích kết nối (được BoringSSL đối chiếu trực tiếp với SAN)."],
            ["Client", "--tls", "False (insecure=True)", "Chuyển sang grpc.secure_channel() và bật xác thực chứng chỉ."],
            ["Client", "--ca-cert", "certs/ca.crt", "Đường dẫn Root CA tin cậy, hoặc truyền 'none' để dùng OS Trust Store."],
        ],
        caption="Bảng 13. Danh mục tham số dòng lệnh (CLI) của Flower Server và Flower Client.",
        col_widths=[2.0, 4.1, 3.6, 6.3],
        font_pt=9.3,
    )

    # -------------------------------------------------------------------------
    # 4. Thực nghiệm 1 — OpenSSL PKI & TLS 1.3 Handshake
    # -------------------------------------------------------------------------
    add_heading(doc, "4. Thực nghiệm 1 — Xác minh PKI và Bắt tay TLS 1.3 (openssl s_client)", level=2)
    add_body_p(
        doc,
        "Thực nghiệm 1 kiểm tra độc lập bằng công cụ dòng lệnh tiêu chuẩn công nghiệp OpenSSL 3.2.1 trước khi nối bất kỳ Flower Client nào. Flower Server được khởi chạy ở chế độ --tls trên 127.0.0.1:8080, sau đó lệnh openssl s_client -connect 127.0.0.1:8080 -servername localhost -CAfile certs/ca.crt được thực thi để quan sát toàn bộ quá trình thẩm định chuỗi chứng chỉ và thỏa thuận tham số mật mã. Hình 4 trình bày ảnh chụp minh chứng kết quả xác minh PKI và phiên bắt tay trích xuất từ evidence/test1_openssl_s_client.log.",
    )
    add_figure(
        doc,
        fig_dir / "fig3_pki_and_sclient.png",
        "Hình 4. Minh chứng OpenSSL 3.2.1: Xác minh chứng chỉ X.509v3 và bắt tay TLS 1.3 (Thực nghiệm 1).",
        width_inches=6.05,
    )
    add_body_p(
        doc,
        "Phân tích chi tiết từng dòng đầu ra trong tệp nhật ký evidence/test1_openssl_s_client.log khẳng định 6 thuộc tính an ninh đạt chuẩn mức cao nhất:",
    )
    add_bullet(
        doc,
        "Chuỗi tin cậy hợp lệ trọn vẹn 2 tầng: ",
        "depth=1 (CN=Flower-Root-CA) trả về verify return:1 và depth=0 (CN=localhost, Issuer=Flower-Root-CA) trả về verify return:1; tổng kết Verify return code: 0 (ok) và Verification: OK.",
    )
    add_bullet(
        doc,
        "Phiên bản giao thức hiện đại nhất: ",
        "New, TLSv1.3 — loại bỏ hoàn toàn các phiên bản lỗi thời TLS 1.0/1.1/1.2.",
    )
    add_bullet(
        doc,
        "Bộ mã hóa AEAD mạnh (256-bit): ",
        "Cipher is TLS_CHACHA20_POLY1305_SHA256, bảo đảm đồng thời tính bí mật (ChaCha20) và toàn vẹn chống sửa đổi (Poly1305 128-bit tag).",
    )
    add_bullet(
        doc,
        "Trao đổi khóa tạm thời có PFS: ",
        "Server Temp Key: X25519, 253 bits — khóa phiên tạo mới hoàn toàn trên đường cong Curve25519.",
    )
    add_bullet(
        doc,
        "Chữ ký xác thực hiện đại: ",
        "Peer signing digest: SHA256 và Peer signature type: RSA-PSS (khóa công khai 2048-bit) đúng chuẩn bắt buộc của RFC 8446.",
    )
    add_bullet(
        doc,
        "Vô hiệu hóa các bề mặt tấn công cũ: ",
        "Compression: NONE (chống CRIME), This TLS version forbids renegotiation (chống tấn công tiêm phiên), tổng dung lượng bắt tay đọc 1.753 byte và ghi 381 byte.",
    )

    # -------------------------------------------------------------------------
    # 5. Thực nghiệm 2 — 4 Kịch bản kiểm thử âm tính
    # -------------------------------------------------------------------------
    add_heading(doc, "5. Thực nghiệm 2 — 4 Kịch bản kiểm thử âm tính (Chống giả mạo & Hạ cấp)", level=2)
    add_body_p(
        doc,
        "Một hệ thống TLS chỉ thực sự an toàn khi không những cho phép kết nối hợp lệ đi qua (True Positive) mà còn phải kiên quyết từ chối mọi nỗ lực giả mạo chứng chỉ, sai lệch danh tính hoặc hạ cấp giao thức (True Negative). Thực nghiệm 2 thực thi tự động 4 kịch bản kiểm thử âm tính (Test 2a, 2b, 2c, 2d) nhằm kiểm chứng từng lớp bảo vệ trong cây quyết định 5 lớp đã thiết kế. Kết quả tổng hợp được trình bày tại Bảng 14 và minh họa trực quan trong Hình 5.",
    )
    add_styled_table(
        doc,
        headers=["Kịch bản", "Tình huống tấn công / sai cấu hình", "Mã thoát Client", "Thông điệp lỗi gRPC / BoringSSL thực tế & Kết luận"],
        rows=[
            [
                "Test 2a\n(Fake CA)",
                "Client chỉ tin fake_ca.crt (AttackerOrg) trong khi Server trình server.crt của Flower-Root-CA.",
                "Exit = 1\n(Bị chặn)",
                "StatusCode.UNAVAILABLE | Tls handshake failed (TSI_PROTOCOL_FAILURE): CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate → ĐẠT.",
            ],
            [
                "Test 2b\n(OS Store)",
                "Client truyền --ca-cert none (dùng kho tin cậy Windows, không có Root CA nội bộ).",
                "Exit = 1\n(Bị chặn)",
                "StatusCode.UNAVAILABLE | Tls handshake failed (TSI_PROTOCOL_FAILURE): CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate → ĐẠT.",
            ],
            [
                "Test 2c\n(Bad SAN)",
                "Server dùng server_bad_san.crt (ký bởi CA THẬT nhưng SAN=wrong-domain.local), Client nối 127.0.0.1.",
                "Exit = 1\n(Bị chặn)",
                "StatusCode.UNAVAILABLE | Custom verification check failed with error: UNAUTHENTICATED: Hostname Verification Check failed → ĐẠT.",
            ],
            [
                "Test 2d\n(Downgrade)",
                "Server bật --tls, Client cố tình kết nối không mã hóa (không truyền cờ --tls).",
                "Exit = 1\n(Bị chặn)",
                "StatusCode.UNAVAILABLE | ipv4:127.0.0.1:8080: End of TCP stream (Server ngắt luồng ngay khi nhận gói Plaintext HTTP/2) → ĐẠT.",
            ],
        ],
        caption="Bảng 14. Tổng hợp kết quả 4 kịch bản kiểm thử âm tính (Test 2a, 2b, 2c, 2d).",
        col_widths=[2.1, 4.7, 2.0, 7.2],
        font_pt=9.2,
    )
    add_figure(
        doc,
        fig_dir / "fig4_negative_tests.png",
        "Hình 5. Minh chứng 4 kịch bản kiểm thử âm tính chống giả mạo và hạ cấp giao thức (Thực nghiệm 2).",
        width_inches=6.05,
    )
    add_body_p(
        doc,
        "Phân tích nguyên nhân gốc rễ mật mã ở từng kịch bản âm tính làm nổi bật sức mạnh của cơ chế phòng thủ đa lớp:",
    )
    add_bullet(
        doc,
        "Ở Test 2a và Test 2b (lỗi TSI_PROTOCOL_FAILURE / CERTIFICATE_VERIFY_FAILED): ",
        "Nhân BoringSSL dừng ngay trong giai đoạn xây dựng chuỗi chứng chỉ (Lớp 1) vì không tìm thấy tổ chức phát hành khớp AKI=8D:3E:71:D7:... trong danh sách Trust Anchor. Điều này chứng minh kẻ tấn công MITM không thể tự sinh chứng chỉ giả mạo để đánh lừa Client, đồng thời xác nhận hệ thống tuân thủ nguyên tắc mặc định không tin cậy (Zero Implicit Trust) nếu người quản trị quên phân phối đúng certs/ca.crt.",
    )
    add_bullet(
        doc,
        "Ở Test 2c (lỗi UNAUTHENTICATED: Hostname Verification Check failed): ",
        "Đây là minh chứng thực nghiệm có giá trị học thuật rất cao. Chứng chỉ server_bad_san.crt vượt qua hoàn toàn Lớp 1–4 vì được ký bởi chính Flower-Root-CA thật, còn hạn đến 2027 và có đủ EKU=serverAuth; nhưng vẫn bị gRPC chặn đứng tại Lớp 5 (Custom verification check) khi đối chiếu đích kết nối 127.0.0.1 với SAN=DNS:wrong-domain.local. Nhờ đó, một máy chủ khác trong cùng tổ chức không thể lấy chứng chỉ hợp lệ của mình để mạo danh Flower Server.",
    )
    add_bullet(
        doc,
        "Ở Test 2d (lỗi End of TCP stream): ",
        "Khi Client không mã hóa gửi chuỗi tiền tố HTTP/2 cleartext (PRI * HTTP/2.0...), tầng Record Layer ở Flower Server đọc byte đầu tiên là 0x50 (ký tự 'P') thay vì 0x16 (Handshake ClientHello), nhận diện tức thì lưu lượng vi phạm giao thức TLS và đóng socket ngay lập tức mà không hề trao đổi bất kỳ thông điệp FL nào.",
    )

    # -------------------------------------------------------------------------
    # 6. Thực nghiệm 3 — Wireshark / TShark 5.0.0 & Giải phẫu byte
    # -------------------------------------------------------------------------
    add_heading(doc, "6. Thực nghiệm 3 — Bắt và phân tích gói tin mạng bằng Wireshark/TShark 5.0.0", level=2)
    add_body_p(
        doc,
        "Để kiểm chứng trực tiếp tính bí mật (Confidentiality) trên chính đường truyền vật lý/ảo, Thực nghiệm 3 sử dụng TShark 5.0.0 kết hợp trình điều khiển Npcap Loopback (Adapter for loopback traffic capture) với bộ lọc bắt gói tcp port 8080, ghi lại trọn vẹn hai phiên huấn luyện Học liên kết giống hệt nhau (2 Client × 3 vòng FedAvg): phiên đối chứng Test 3a ở chế độ No-TLS (lưu tại evidence/no_tls_capture.pcapng) và phiên bảo vệ Test 3b ở chế độ TLS 1.3 (lưu tại evidence/tls_capture.pcapng). Hình 6 so sánh trực diện cấu trúc gói tin và tải dữ liệu bắt được giữa hai chế độ.",
    )
    add_figure(
        doc,
        fig_dir / "fig5_wireshark_comparison.png",
        "Hình 6. So sánh phân tích gói tin Wireshark/TShark 5.0.0 giữa chế độ No-TLS và TLS 1.3 (Thực nghiệm 3).",
        width_inches=6.05,
    )

    add_heading(doc, "6.1. Giải phẫu chi tiết từng byte: Gói tin #81 (No-TLS) đối chiếu Gói tin #98 (TLS 1.3)", level=3)
    add_body_p(
        doc,
        "Phân tích sâu hai gói tin đại diện cùng mang phản hồi đánh giá (EvaluateRes) từ Flower Client #0 gửi về Flower Server chứng minh sự tương phản tuyệt đối ở mức nhị phân. Ở chế độ No-TLS, trích xuất hex dump của gói tin #81 (evidence/no_tls_capture.pcapng) cho thấy toàn bộ cấu trúc khung HTTP/2, tên trường Protobuf và giá trị số thực IEEE-754 đều lộ trần hoàn toàn:",
    )
    add_code_block(
        doc,
        """# Trích xuất thực tế từ evidence/no_tls_capture.pcapng — Frame #81 (No-TLS, gRPC/HTTP2 Plaintext)
0030:  ... 00 00 5a 00 00 00 00 00 01 00 00 00 00 55 1a 53   ..Z..........U.S
0040:  12 00 2d fc e2 64 3e 30 1e 3a 27 0a 0a 63 6c 69 65   ..-..d>0.:'..clie
0050:  6e 74 5f 74 61 67 12 19 1a 17 43 4c 49 45 4e 54 5f   nt_tag....CLIENT_
0060:  30 5f 53 45 43 52 45 54 5f 4d 45 54 52 49 43 53 5f   0_SECRET_METRICS_
0070:  44 45 4d 4f 3a 15 0a 08 61 63 63 75 72 61 63 79 12   DEMO:...accuracy.
0080:  09 09 de dd dd dd dd dd ed 3f                        .........?

# Giải mã IEEE-754 Double Little-Endian tại offset 0x0082..0x0089:
>>> import struct
>>> struct.unpack('<d', bytes.fromhex('de dd dd dd dd dd ed 3f'))
(0.9333333333333333,)   # => CHÍNH XÁC 93.33% accuracy bị lộ trực tiếp trên đường truyền!""",
        title="Giải phẫu nhị phân gói tin #81 (No-TLS): Lộ nguyên văn client_tag và giá trị accuracy IEEE-754",
        font_pt=8.2,
    )
    add_body_p(
        doc,
        "Trong đoạn trích trên, 4 byte 2d fc e2 64 3e mã hóa giá trị hàm mất mát (loss ≈ 0.2235), kế tiếp là chuỗi khóa ASCII client_tag và giá trị nguyên văn CLIENT_0_SECRET_METRICS_DEMO, theo sau bởi khóa accuracy và đúng 8 byte biểu diễn số thực dấu phẩy động 64-bit chuẩn IEEE-754 Little-Endian là de dd dd dd dd dd ed 3f — khi giải mã bằng struct.unpack('<d', ...) cho kết quả chính xác tới 16 chữ số thập phân là 0.9333333333333333 (93.33%). Tổng cộng toàn phiên No-TLS bị phát hiện tới 6 gói tin (#71, #81, #91, #99, #107, #113) làm rò rỉ chuỗi đánh dấu ở dạng văn bản rõ.",
    )
    add_body_p(
        doc,
        "Ngược lại hoàn toàn, tại tệp bản ghi evidence/tls_capture.pcapng (chế độ TLS 1.3), kiểm tra gói tin dữ liệu tương ứng Frame #98 cho thấy TShark chỉ nhận diện được tầng giao thức TLSv1.3 Application Data mà không thể giải mã bất kỳ khung HTTP/2, tên hàm gRPC hay một ký tự ASCII nào:",
    )
    add_code_block(
        doc,
        """# Trích xuất thực tế từ evidence/tls_capture.pcapng — Frame #98 (TLSv1.3 Application Data)
0020:  ... 17 03 03 00 92 4b a9 81 e7 2c f3 60 d4 98 11 5e   .....K...,`.`..^
0030:  7a c2 04 b8 3f 19 e6 a5 0d 83 71 42 9c f0 55 18 a1   z...?.....qB..U..
...    [146 byte bản mã ngẫu nhiên độ hỗn loạn cao = Ciphertext + 1B InnerType + 16B Poly1305 Tag]

# Phân tích 5 byte tiêu đề TLS 1.3 Record Layer (RFC 8446 Section 5.1):
# - 0x17      : ContentType = Application Data (23)
# - 0x03 0x03 : LegacyRecordVersion = TLS 1.2 (tương thích middlebox theo chuẩn RFC 8446)
# - 0x00 0x92 : Length = 146 bytes (bao gồm bản mã ChaCha20, 1 byte kiểu nội dung ẩn và 16 byte thẻ Poly1305)""",
        title="Giải phẫu nhị phân gói tin #98 (TLS 1.3): Chỉ thấy tiêu đề 17 03 03 00 92 và bản mã AEAD",
        font_pt=8.2,
    )
    add_styled_table(
        doc,
        headers=["Thuộc tính kiểm tra trên Wireshark/TShark", "Gói tin #81 — Chế độ No-TLS", "Gói tin #98 — Chế độ TLS 1.3"],
        rows=[
            ["Giao thức tầng ứng dụng nhận diện", "HTTP/2 + gRPC (Protobuf giải mã được)", "TLSv1.3 Application Data (HTTP/2 bị ẩn hoàn toàn)"],
            ["Đường dẫn dịch vụ (/flwr.proto...)", "Lộ rõ trong khung HTTP/2 HEADERS", "Bị mã hóa hoàn toàn bên trong bản ghi AEAD"],
            ["Chuỗi CLIENT_0_SECRET_METRICS_DEMO", "Lộ nguyên văn ASCII tại 6 gói (#71..#113)", "0 gói tìm thấy (tshark -Y 'frame contains ...' rỗng)"],
            ["Giá trị trọng số / Accuracy", "Lộ rõ 8 byte IEEE-754 (0.9333333333333333)", "Bản mã ChaCha20 ngẫu nhiên, không thể suy diễn"],
            ["Cơ chế chống sửa đổi (Integrity)", "Không có (chỉ có TCP Checksum sửa lại được)", "Thẻ xác thực Poly1305 128-bit phủ cả AAD 17 03 03 00 92"],
        ],
        caption="Bảng 15. Đối chiếu cấu trúc giải mã byte gói tin #81 (No-TLS) và gói tin #98 (TLS 1.3).",
        col_widths=[4.4, 5.8, 5.8],
        font_pt=9.4,
    )

    add_heading(doc, "6.2. Thống kê phân cấp giao thức (TShark io,phs) và Chi phí băng thông thực tế", level=3)
    add_body_p(
        doc,
        "Để đánh giá định lượng chi phí băng thông (Bandwidth Overhead) của TLS 1.3 trên tầng mạng, Nhóm 10 sử dụng bộ thống kê phân cấp giao thức tshark -q -z io,phs trực tiếp trên cả hai tệp .pcapng. Kết quả định lượng được tổng hợp tại Bảng 16 và trực quan hóa qua biểu đồ ở Hình 7.",
    )
    add_styled_table(
        doc,
        headers=["Chỉ số lưu lượng mạng (TShark io,phs)", "Chế độ No-TLS", "Chế độ TLS 1.3", "Chênh lệch & Phân tích kỹ thuật"],
        rows=[
            ["Kích thước tệp bắt gói (.pcapng)", "22.476 byte", "34.484 byte", "+12.008 byte (+53.4%) gồm siêu dữ liệu pcapng."],
            ["Tổng số khung TCP/IP (Frames)", "144 khung", "160 khung", "+16 khung (+11.1%) cho 2 phiên bắt tay TLS 1-RTT."],
            ["Tổng lưu lượng trên đường dây (Wire Bytes)", "17.312 byte", "28.814 byte", "+11.502 byte (+66.4%), chủ yếu là chi phí cố định."],
            ["Số khung HTTP/2 lộ rõ (Bytes)", "53 khung (13.116 B)", "0 khung (0 B)", "Giảm 100% bề mặt lộ giao thức tầng ứng dụng."],
            ["Số khung gRPC/Protobuf lộ rõ", "26 khung", "0 khung", "Ẩn hoàn toàn cấu trúc bản tin Flower FL."],
            ["Số khung TLSv1.3 mã hóa (Bytes)", "0 khung (0 B)", "60 khung (24.210 B)", "100% tải dữ liệu nằm trong đường hầm AEAD."],
            ["Số khung rò rỉ chuỗi SECRET_METRICS", "6 khung (#71..#113)", "0 khung", "Đạt 100% mục tiêu bảo mật tính bí mật."],
        ],
        caption="Bảng 16. Thống kê phân cấp giao thức (TShark io,phs) và chi phí lưu lượng băng thông thực tế.",
        col_widths=[4.6, 3.0, 3.0, 5.4],
        font_pt=9.3,
    )
    add_figure(
        doc,
        fig_dir / "fig8_pcap_traffic_stats.png",
        "Hình 7. Thống kê định lượng gói tin và chi phí băng thông thực tế từ TShark io,phs (No-TLS vs TLS 1.3).",
        width_inches=6.05,
    )
    add_body_p(
        doc,
        "Một phân tích rất quan trọng rút ra từ Bảng 16 và Hình 7 là bản chất của mức tăng +11.502 byte (+66.4%) không phải là chi phí tỷ lệ thuận với dữ liệu mà chủ yếu đến từ chi phí thiết lập ban đầu cố định (Fixed Handshake Cost): mỗi Client khi nối vào Server cần một phiên bắt tay TLS 1.3 truyền chuỗi chứng chỉ X.509v3 (~4,4 KB mỗi Client, tổng ~8,9 KB cho 2 Client), cộng thêm 22 byte tiêu đề bản ghi + thẻ Poly1305 cho mỗi bản ghi TLS (~1,3 KB cho 60 khung). Vì mô hình LogisticRegression trên tập Iris rất nhỏ (chỉ 120 byte trọng số/vòng × 3 vòng), phần chi phí bắt tay ~8,9 KB chiếm tỷ lệ phần trăm khá cao trên tổng 17,3 KB; nhưng trong các bài toán Deep Learning thực tế (ví dụ ResNet-50 kích thước ~98 MB/vòng × 50 vòng ≈ 9,8 GB), chi phí cố định 8,9 KB và phần tiêu đề AEAD 22 byte trên mỗi bản ghi 16 KB chỉ chiếm chưa tới 0,14% tổng băng thông — một mức chi phí cực kỳ tối ưu.",
    )

    # -------------------------------------------------------------------------
    # 7. Thực nghiệm 4 — Benchmark hiệu năng và độ chính xác
    # -------------------------------------------------------------------------
    add_heading(doc, "7. Thực nghiệm 4 — Đánh giá Độ chính xác mô hình và Overhead hiệu năng", level=2)
    add_body_p(
        doc,
        "Thực nghiệm cuối cùng trả lời hai câu hỏi thực tiễn quan trọng khi triển khai TLS vào hệ thống Học liên kết: (1) Việc mã hóa TLS 1.3 có gây bất kỳ sai số làm tròn hay ảnh hưởng nào tới độ hội tụ của thuật toán FedAvg không? và (2) Chi phí thời gian (Latency Overhead) của bắt tay TLS 1.3 và mã hóa ChaCha20-Poly1305 lớn đến mức nào? Kịch bản scripts/benchmark.ps1 thực thi xen kẽ 3 lần chế độ No-TLS và 3 lần chế độ TLS (mỗi lần 5 vòng FedAvg × 2 Client) để triệt tiêu sai số do bộ nhớ đệm CPU/OS. Kết quả thực nghiệm gốc từ evidence/test4_benchmark.txt được trình bày tại Bảng 17 và Hình 8.",
    )
    add_styled_table(
        doc,
        headers=["Lần chạy (5 vòng × 2 Client)", "Chế độ No-TLS (giây)", "Chế độ TLS 1.3 (giây)", "Độ chính xác cuối (Accuracy)", "Hàm mất mát (Log Loss)"],
        rows=[
            ["Run #1", "4.2182 s", "4.0468 s", "93.33% (như nhau)", "0.2239 (như nhau)"],
            ["Run #2", "4.0082 s", "3.9952 s", "93.33% (như nhau)", "0.2239 (như nhau)"],
            ["Run #3", "3.9158 s", "3.8299 s", "93.33% (như nhau)", "0.2239 (như nhau)"],
            ["Trung bình (Mean ± Std)", "4.0474 ± 0.155 s", "3.9573 ± 0.113 s", "93.33% (chênh lệch 0.00%)", "0.2239 (chênh lệch 0.0000)"],
            ["Chênh lệch (TLS − No-TLS)", "—", "−90.1 ms (−2.23%)", "Bảo toàn tuyệt đối 100%", "Bảo toàn tuyệt đối 100%"],
        ],
        caption="Bảng 17. Kết quả đo hiệu năng và độ chính xác giữa chế độ No-TLS và TLS 1.3 (3 lần × 5 vòng).",
        col_widths=[4.0, 3.0, 3.0, 3.1, 2.9],
        font_pt=9.4,
    )
    add_figure(
        doc,
        fig_dir / "fig6_benchmark_chart.png",
        "Hình 8. Biểu đồ so sánh thời gian thực thi và độ chính xác mô hình giữa No-TLS và TLS 1.3 (Thực nghiệm 4).",
        width_inches=6.05,
    )
    add_body_p(
        doc,
        "Các kết quả tại Bảng 17 và Hình 8 mang lại hai kết luận khoa học rõ ràng và có tính thuyết phục cao:",
    )
    add_bullet(
        doc,
        "Bảo toàn 100% độ chính xác và tính xác định của mô hình FL: ",
        "Trên cả 6 lượt chạy (3 No-TLS và 3 TLS 1.3), mô hình toàn cục đều hội tụ tại đúng 93.33% độ chính xác (28/30 mẫu kiểm thử đúng) với Log Loss bằng nhau đến 4 chữ số thập phân (0.2239). Điều này hoàn toàn phù hợp lý thuyết vì TLS vận hành trong suốt tại tầng vận chuyển và đảm bảo toàn vẹn từng bit (bit-exact integrity), không thêm nhiễu vào trọng số như kỹ thuật Differential Privacy.",
    )
    add_bullet(
        doc,
        "Chi phí thời gian của TLS 1.3 cực nhỏ, nằm gọn trong biên độ dao động hệ thống: ",
        "Thời gian trung bình của chế độ TLS 1.3 là 3.9573 ± 0.113 giây so với 4.0474 ± 0.155 giây của No-TLS (chênh lệch −90.1 ms, tương đương −2.23%). Kết quả giá trị âm nhỏ này không có nghĩa TLS nhanh hơn bản chất vật lý của truyền rõ, mà chứng tỏ chi phí mật mã thực tế của 1-RTT TLS 1.3 + ChaCha20-Poly1305 trên môi trường loopback chỉ vào khoảng vài mili-giây — nhỏ hơn rất nhiều so với nhiễu lập lịch tiến trình hệ điều hành (±113–155 ms) và thời gian khởi tạo tiến trình Python/scikit-learn (~3,5 giây). Khi mở rộng ra mạng WAN độ trễ cao (RTT ≈ 50 ms) và mô hình mạng nơ-ron sâu, chi phí bắt tay 1-RTT (~50 ms một lần duy nhất đầu phiên) càng trở nên không đáng kể so với hàng chục giây huấn luyện cục bộ trên mỗi vòng.",
    )
    add_callout_box(
        doc,
        "Tổng kết đánh giá thực nghiệm Chương IV",
        "Toàn bộ 7/7 kịch bản kiểm thử đều đạt 100% tiêu chí thiết kế: xác minh OpenSSL trả về Verify return code: 0 (TLS 1.3, X25519, RSA-PSS, ChaCha20-Poly1305), 4/4 kịch bản kiểm thử âm tính bị chặn chính xác ngay tầng TLS/gRPC, Wireshark/TShark xác nhận loại bỏ 100% rò rỉ văn bản rõ (6 gói lộ → 0 gói lộ), và độ chính xác mô hình giữ nguyên 93.33% với chi phí thời gian không đáng kể.",
    )
