"""Chapter III: System Architecture, PKI Design, FL Setup, and Security Test Matrix."""

from __future__ import annotations

from pathlib import Path
import docx
from .doc_helpers import (
    add_body_p,
    add_bullet,
    add_callout_box,
    add_figure,
    add_heading,
    add_styled_table,
)


def append_chapter3(doc: docx.Document, fig_dir: Path) -> None:
    add_heading(doc, "CHƯƠNG III. THIẾT KẾ HỆ THỐNG GIAO TIẾP AN TOÀN CHO FLOWER", level=1, page_break_before=True)
    add_body_p(
        doc,
        "Dựa trên mô hình mối đe dọa STRIDE phân tích tại Chương I và nền tảng mật mã học PKI/TLS 1.3 ở Chương II, Chương III trình bày thiết kế kỹ thuật hoàn chỉnh cho hệ thống Học liên kết an toàn sử dụng framework Flower và bộ công cụ OpenSSL 3.2.1. Các quyết định thiết kế tập trung vào bốn mục tiêu: (1) kiến trúc mô-đun sạch sẽ cho phép chuyển đổi đối chứng tức thời giữa chế độ No-TLS (Baseline) và TLS 1.3 trên cùng một mã nguồn; (2) hạ tầng PKI tự ký tuân thủ nghiêm ngặt chuẩn X.509v3 kèm các chứng chỉ âm tính để kiểm thử toàn diện; (3) kịch bản học liên kết xác định (deterministic) trên dữ liệu Iris giúp định lượng chính xác ảnh hưởng của TLS lên độ hội tụ mô hình; và (4) bộ 7 kịch bản kiểm thử tự động bao phủ cả khía cạnh xác thực, giải phẫu gói tin mạng lẫn đo hiệu năng.",
    )

    # -------------------------------------------------------------------------
    # 1. Kiến trúc tổng thể
    # -------------------------------------------------------------------------
    add_heading(doc, "1. Kiến trúc tổng thể hệ thống 2 tầng", level=2)
    add_body_p(
        doc,
        "Hệ thống được tổ chức theo mô hình Client–Server phân tầng gồm hai lớp chức năng độc lập nhưng phối hợp chặt chẽ (minh họa tại Hình 2): Tầng Mặt phẳng Điều khiển PKI (PKI Control Plane) vận hành ngoại tuyến bởi bộ công cụ OpenSSL 3.2.1 nhằm khởi tạo, ký phát hành và kiểm chứng các chứng chỉ X.509v3; và Tầng Mặt phẳng Dữ liệu Học liên kết (Federated Learning Data Plane) nơi Flower Server điều phối các Flower Client qua giao thức gRPC trên nền HTTP/2 được bao bọc bởi đường hầm mã hóa TLS 1.3.",
    )
    add_figure(
        doc,
        fig_dir / "fig1_architecture.png",
        "Hình 2. Kiến trúc hệ thống giao tiếp an toàn trong Flower (Federated Learning) với OpenSSL TLS 1.3.",
        width_inches=6.05,
    )
    add_body_p(
        doc,
        "Thiết kế phân tách hai tầng mang lại lợi thế bảo mật quan trọng theo nguyên lý phân tách đặc quyền (Separation of Privilege): khóa riêng của Root CA (ca.key) chỉ được sử dụng trong thời khắc ký chứng chỉ tại tầng PKI và không bao giờ cần nạp vào bộ nhớ của Flower Server hay phân phối cho Client. Khi hệ thống vận hành, mỗi thành phần chỉ nắm giữ đúng lượng vật liệu mật mã tối thiểu (Principle of Least Privilege):",
    )
    add_bullet(
        doc,
        "Flower Server (127.0.0.1:8080): ",
        "Nạp bộ ba tệp (certs/ca.crt, certs/server.crt, certs/server.key) thông qua hàm load_tls_certificates() khi bật cờ --tls. Khóa riêng server.key dùng để ký chứng minh quyền sở hữu trong thông điệp CertificateVerify, còn server.crt được gửi sang Client để thẩm định chuỗi tin cậy.",
    )
    add_bullet(
        doc,
        "Flower Clients (Client #0 và Client #1): ",
        "Mỗi Client duy trì cục bộ phân vùng dữ liệu riêng (không bao giờ rời khỏi tiến trình Client) và chỉ cần nạp duy nhất tệp chứng chỉ công khai tin cậy certs/ca.crt (Trust Anchor) vào tham số root_certificates của fl.client.start_client(). Khi tắt cờ --tls (chế độ Baseline), Client đặt insecure=True để đối chiếu trực tiếp rủi ro truyền văn bản rõ.",
    )
    add_bullet(
        doc,
        "Kênh giám sát mạng (Wireshark / TShark 5.0.0 trên Npcap Loopback): ",
        "Đứng ở vị trí tương đương kẻ tấn công nghe lén thụ động trên giao diện Adapter for loopback traffic capture, ghi lại toàn bộ luồng TCP cổng 8080 dưới định dạng .pcapng để đối chứng độc lập tính hiệu lực của lớp mã hóa TLS 1.3.",
    )

    # -------------------------------------------------------------------------
    # 2. Thiết kế PKI và quản trị khóa
    # -------------------------------------------------------------------------
    add_heading(doc, "2. Thiết kế Hạ tầng PKI và Quản trị khóa bí mật", level=2)
    add_body_p(
        doc,
        "Để phục vụ đồng thời hai yêu cầu — vận hành an toàn thực sự (Positive Operation) và chứng minh năng lực chống tấn công/sai cấu hình (Negative Testing) — Nhóm 10 thiết kế hạ tầng PKI gồm 4 bộ chứng chỉ X.509v3 được tự động hóa hoàn toàn qua kịch bản scripts/generate_certs.ps1 cùng 3 tệp hồ sơ cấu hình OpenSSL (ca.cnf, server.ext, server_bad_san.ext). Bảng 9 tổng hợp toàn bộ thông số định danh thực tế (Subject, Issuer, Serial Number, độ dài khóa, thời hạn và phần mở rộng) đã được sinh ra và kiểm chứng trong đồ án.",
    )
    add_styled_table(
        doc,
        headers=["Tệp chứng chỉ", "Thuật toán & Độ dài", "Subject DN & Số Sê-ri (Hex rút gọn)", "Phần mở rộng X.509v3 & Mục đích sử dụng"],
        rows=[
            [
                "certs/ca.crt\n(Root CA chính)",
                "RSA 4096-bit\nSHA-256\n(10 năm: 2026–2036)",
                "CN=Flower-Root-CA, O=UIT-IE105, OU=InfoSec\nSerial: 5C9CADD4E28D...49BFE42E4\nSKI = AKI = 8D:3E:71:D7:AF:19:...",
                "basicConstraints=critical, CA:TRUE, pathlen:0;\nkeyUsage=critical, keyCertSign, cRLSign.\nLàm Trust Anchor duy nhất phát cho các Flower Client.",
            ],
            [
                "certs/server.crt\n(Server hợp lệ)",
                "RSA 2048-bit\nSHA-256\n(1 năm: 2026–2027)",
                "CN=localhost, O=UIT-IE105, OU=FlowerServer\nIssuer: Flower-Root-CA\nSerial: 76F7829896B2...62DB60767D\nSKI = 51:0D:1B:15:..., AKI = 8D:3E:71:D7:...",
                "CA:FALSE; keyUsage=digitalSignature, keyEncipherment;\nEKU=serverAuth; SAN=DNS:localhost, IP:127.0.0.1.\nChứng chỉ chính thức cho Flower Server (Test 1, 3b, 4).",
            ],
            [
                "certs/server_bad_san.crt\n(Sai tên miền SAN)",
                "RSA 2048-bit\nSHA-256\n(1 năm: 2026–2027)",
                "CN=wrong-domain.local, O=UIT-IE105\nIssuer: Flower-Root-CA (CA thật!)\nSerial: 76F7829896B2...62DB60767E",
                "CA:FALSE; EKU=serverAuth;\nSAN=DNS:wrong-domain.local (không chứa 127.0.0.1).\nDùng cho Test 2c: chứng minh gRPC chặn sai Hostname dù CA hợp lệ.",
            ],
            [
                "certs/fake_ca.crt\n(Root CA giả mạo)",
                "RSA 2048-bit\nSHA-256\n(1 năm: 2026–2027)",
                "CN=Fake-Root-CA, O=AttackerOrg\nSelf-signed\nSerial: 53F3031956C0...8F2B6B4B1",
                "CA:TRUE; keyUsage=keyCertSign, cRLSign.\nDùng cho Test 2a: mô phỏng chứng chỉ từ tổ chức lạ không khớp Trust Anchor.",
            ],
        ],
        caption="Bảng 9. Danh mục 4 bộ chứng chỉ X.509v3 và thông số định danh thực tế trong đồ án.",
        col_widths=[3.1, 2.7, 4.9, 5.3],
        font_pt=9.2,
    )
    add_body_p(
        doc,
        "Điểm tinh tế trong thiết kế quản trị khóa bí mật của đồ án là chính sách vệ sinh an toàn kho mã nguồn (Security Hygiene Policy) được thực thi đồng bộ ở cả ba lớp: tệp .gitignore chặn triệt để mọi khóa bí mật (*.key), yêu cầu ký (*.csr) và tệp theo dõi số sê-ri (*.srl) không bao giờ lọt lên GitHub; kịch bản đóng gói scripts/package_submission.py thực hiện kiểm tra hậu kiểm (Post-Packaging Audit) quét toàn bộ danh mục tệp trong gói .zip để bảo đảm 0 tệp khóa riêng xuất hiện trong sản phẩm nộp; đồng thời người dùng ở bất kỳ máy nào khác chỉ cần chạy một lệnh duy nhất scripts/generate_certs.ps1 để tái tạo sạch sẽ toàn bộ hạ tầng PKI cục bộ với khóa bí mật mới hoàn toàn.",
    )

    # -------------------------------------------------------------------------
    # 3. Luồng bắt tay & Cây quyết định xác thực
    # -------------------------------------------------------------------------
    add_heading(doc, "3. Thiết kế Luồng bắt tay TLS 1.3 và Cây quyết định xác thực 5 lớp", level=2)
    add_body_p(
        doc,
        "Để trực quan hóa toàn bộ trình tự trao đổi gói tin từ lúc mở kết nối TCP đến khi hoàn tất các vòng huấn luyện FedAvg, Hình 3 trình bày biểu đồ trình tự (Sequence Diagram) của phiên giao tiếp Flower–TLS 1.3 kết hợp với quy trình thẩm định chứng chỉ ở phía Client.",
    )
    add_figure(
        doc,
        fig_dir / "fig2_tls13_handshake.png",
        "Hình 3. Quy trình bắt tay TLS 1.3 (1-RTT) và xác thực chứng chỉ X.509v3 trong Flower.",
        width_inches=6.05,
    )
    add_body_p(
        doc,
        "Tại giai đoạn thẩm định trên Flower Client (bên trong nhân gRPC/BoringSSL), kết nối chỉ vượt qua cổng kiểm soát khi đồng thời thỏa mãn 5 điều kiện liên tiếp trong cây quyết định Fail-Closed:",
    )
    add_bullet(
        doc,
        "Lớp 1 — Khớp chuỗi tin cậy CA (Trust Anchor Verification): ",
        "Tìm chứng chỉ CA có Subject và SKI khớp với Issuer và AKI của chứng chỉ Server trong kho tin cậy root_certificates. Nếu sử dụng kho tin cậy hệ điều hành (không chứa Flower-Root-CA) hoặc dùng fake_ca.crt, gRPC lập tức báo lỗi CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate.",
    )
    add_bullet(
        doc,
        "Lớp 2 — Xác minh chữ ký điện tử & Quyền sở hữu khóa (Signature & Proof-of-Possession): ",
        "Kiểm tra chữ ký RSA-SHA256 của CA trên chứng chỉ Server, đồng thời kiểm tra chữ ký RSA-PSS của chính Server trong thông điệp CertificateVerify trên toàn bộ Transcript-Hash để chắc chắn Server đang thực sự nắm giữ server.key.",
    )
    add_bullet(
        doc,
        "Lớp 3 — Kiểm tra hiệu lực thời gian (Validity Period): ",
        "Đảm bảo đồng hồ hệ thống hiện tại nằm gọn trong đoạn [NotBefore, NotAfter] của cả Root CA lẫn Server.",
    )
    add_bullet(
        doc,
        "Lớp 4 — Kiểm tra ràng buộc mục đích (BasicConstraints, KeyUsage & EKU): ",
        "Xác nhận Root CA có CA:TRUE và keyCertSign; chứng chỉ lá có CA:FALSE, digitalSignature và EKU chứa serverAuth.",
    )
    add_bullet(
        doc,
        "Lớp 5 — Đối chiếu danh tính máy chủ qua SAN (Hostname/IP Verification): ",
        "So khớp đích kết nối (127.0.0.1 hoặc localhost) với danh sách IP Address và DNS trong trường Subject Alternative Name. Nếu chứng chỉ chỉ chứa wrong-domain.local (Test 2c), dù chữ ký CA hoàn toàn hợp lệ, gRPC vẫn chặn đứng ở lớp này với thông báo UNAUTHENTICATED: Hostname Verification Check failed.",
    )
    add_callout_box(
        doc,
        "Cơ chế chống hạ cấp về Plaintext ở phía Server",
        "Ở chiều ngược lại, khi Flower Server đã kích hoạt cổng bảo mật add_secure_port() (Test 2d), mọi Client cố tình mở kết nối không mã hóa (gửi tiền tố HTTP/2 văn bản rõ 'PRI * HTTP/2.0\\r\\n\\r\\nSM\\r\\n\\r\\n') sẽ bị bộ phân tích bản ghi TLS ở phía Server bác bỏ ngay lập tức vì không phải bản ghi ClientHello hợp lệ (byte đầu tiên khác 0x16), dẫn tới đóng luồng TCP tức thời (End of TCP stream).",
    )

    # -------------------------------------------------------------------------
    # 4. Thiết kế mô hình FL và Tập dữ liệu
    # -------------------------------------------------------------------------
    add_heading(doc, "4. Thiết kế mô hình Học liên kết và Tập dữ liệu thử nghiệm", level=2)

    add_heading(doc, "4.1. Tập dữ liệu Iris và Chiến lược phân hoạch StratifiedKFold", level=3)
    add_body_p(
        doc,
        "Để tập trung tối đa nguồn lực phân tích vào khía cạnh an ninh mạng, độ lặp lại thực nghiệm (reproducibility) và khả năng chạy nhanh trên mọi máy tính phổ thông mà không cần GPU, hệ thống sử dụng tập dữ liệu chuẩn mực Iris (UCI Machine Learning Repository / scikit-learn) gồm 150 mẫu hoa thuộc 3 loài (Iris-setosa, Iris-versicolor, Iris-virginica — mỗi loài đúng 50 mẫu) với 4 đặc trưng số thực liên tục (chiều dài/rộng đài hoa và cánh hoa). Quy trình tiền xử lý và phân hoạch trong src/dataset.py được thiết kế chặt chẽ qua ba bước:",
    )
    add_bullet(
        doc,
        "Bước 1 — Tách tập kiểm thử phân tầng (Stratified Train/Test Split): ",
        "Sử dụng train_test_split(test_size=0.2, stratify=y, random_state=42) để tách 150 mẫu thành 120 mẫu huấn luyện (40 mẫu/lớp) và 30 mẫu kiểm thử chung (10 mẫu/lớp).",
    )
    add_bullet(
        doc,
        "Bước 2 — Chuẩn hóa đặc trưng (StandardScaler): ",
        "Chuẩn hóa các đặc trưng về trung bình 0 và phương sai 1 trên tập huấn luyện rồi áp dụng cùng tham số biến đổi lên tập kiểm thử, giúp bộ tối ưu L-BFGS của hồi quy Logistic hội tụ nhanh và ổn định.",
    )
    add_bullet(
        doc,
        "Bước 3 — Phân hoạch cho các Client bằng StratifiedKFold: ",
        "Thay vì chia ngẫu nhiên (dễ dẫn tới trường hợp một Client bị thiếu hẳn một lớp nhãn gây lệch kích thước ma trận trọng số coef_ khi tổng hợp FedAvg), StratifiedKFold(n_splits=2, shuffle=True, random_state=42) đảm bảo mỗi Client nhận đúng 60 mẫu huấn luyện với tỷ lệ cân bằng hoàn hảo 20 mẫu cho mỗi lớp. Phân bố chi tiết được trình bày tại Bảng 10.",
    )
    add_styled_table(
        doc,
        headers=["Phân vùng dữ liệu", "Tổng số mẫu", "Iris-setosa (Lớp 0)", "Iris-versicolor (Lớp 1)", "Iris-virginica (Lớp 2)", "Vai trò trong hệ thống FL"],
        rows=[
            ["Toàn bộ tập Iris gốc", "150", "50 (33.3%)", "50 (33.3%)", "50 (33.3%)", "Nguồn dữ liệu chuẩn đầu vào (4 đặc trưng)."],
            ["Client #0 (Train Partition 0)", "60", "20 (33.3%)", "20 (33.3%)", "20 (33.3%)", "Huấn luyện cục bộ tại tiến trình Client 0."],
            ["Client #1 (Train Partition 1)", "60", "20 (33.3%)", "20 (33.3%)", "20 (33.3%)", "Huấn luyện cục bộ tại tiến trình Client 1."],
            ["Global Test Set (Evaluation)", "30", "10 (33.3%)", "10 (33.3%)", "10 (33.3%)", "Đánh giá khách quan mô hình toàn cục sau mỗi vòng."],
        ],
        caption="Bảng 10. Thống kê phân bố nhãn tập dữ liệu Iris trên các phân vùng huấn luyện và kiểm thử.",
        col_widths=[3.6, 1.7, 2.2, 2.4, 2.3, 3.8],
        font_pt=9.4,
    )

    add_heading(doc, "4.2. Kiến trúc mô hình LogisticRegression và Chuỗi đánh dấu kiểm chứng", level=3)
    add_body_p(
        doc,
        "Mô hình học máy được chọn là hồi quy Logistic đa lớp (sklearn.linear_model.LogisticRegression với tham số max_iter=100, warm_start=True, random_state=42). Tại mỗi vòng giao tiếp, danh sách tham số trao đổi qua gRPC gồm hai mảng NumPy kiểu float64: ma trận trọng số coef_ kích thước (3, 4) (12 phần tử × 8 byte = 96 byte) và vector hệ số chặn intercept_ kích thước (3,) (3 phần tử × 8 byte = 24 byte). Do scikit-learn chỉ khởi tạo hai thuộc tính này sau lần gọi fit() đầu tiên, hàm set_initial_params() trong src/model.py chủ động khởi tạo ma trận 0 trước khi Server phát tham số vòng 1.",
    )
    add_body_p(
        doc,
        "Bên cạnh mảng trọng số nhị phân, mỗi Flower Client còn gửi kèm từ điển chỉ số đánh giá (Metrics Dictionary) gồm train_accuracy, accuracy và một chuỗi đánh dấu nhận diện có chủ đích là client_tag = 'CLIENT_0_SECRET_METRICS_DEMO' (hoặc CLIENT_1_SECRET_METRICS_DEMO). Việc chèn chuỗi nhận diện này mang ý nghĩa phương pháp luận rõ rệt trong thực nghiệm bảo mật: nó đóng vai trò như một “cảm biến rò rỉ” (Leakage Canary) dễ kiểm chứng khách quan trên Wireshark/TShark — nếu chuỗi này xuất hiện ở dạng văn bản rõ trong tệp bắt gói tin, kênh truyền chắc chắn bị lộ dữ liệu; ngược lại, nếu biến mất hoàn toàn và chỉ còn lại các bản ghi TLS 1.3 17 03 03 có entropy cao, hiệu lực mã hóa được chứng minh trực quan không thể chối cãi.",
    )

    # -------------------------------------------------------------------------
    # 5. Thiết kế 7 kịch bản kiểm thử
    # -------------------------------------------------------------------------
    add_heading(doc, "5. Thiết kế bộ 7 kịch bản kiểm thử bảo mật và hiệu năng", level=2)
    add_body_p(
        doc,
        "Nhằm đánh giá hệ thống một cách toàn diện theo cả ba góc nhìn (Xác thực mật mã – Chống tấn công chủ động/sai cấu hình – Tính bí mật tầng mạng & Hiệu năng), Nhóm 10 thiết kế bộ 7 kịch bản kiểm thử tự động hóa bằng PowerShell (scripts/run_security_tests.ps1 và scripts/benchmark.ps1). Mọi kịch bản đều được định nghĩa rõ ràng tiền điều kiện, tham số chạy và tiêu chí đạt (Pass Criteria) trước khi thực thi như tổng hợp tại Bảng 11.",
    )
    add_styled_table(
        doc,
        headers=["Mã kịch bản", "Mục tiêu kiểm thử", "Cấu hình Server & Client", "Tiêu chí đạt (Expected Pass Criteria)"],
        rows=[
            [
                "Test 1\n(Positive)",
                "Xác minh cấu trúc PKI X.509v3 và bắt tay TLS 1.3 đầy đủ.",
                "Server: --tls (server.crt).\nCông cụ: openssl verify & openssl s_client -CAfile ca.crt.",
                "openssl verify trả về OK; s_client báo Protocol: TLSv1.3, Cipher AEAD, X25519, RSA-PSS, Verify return code: 0 (ok).",
            ],
            [
                "Test 2a\n(Negative)",
                "Chống giả mạo CA / MITM dùng chứng chỉ không tin cậy.",
                "Server: --tls (server.crt).\nClient: --tls --ca-cert certs/fake_ca.crt.",
                "Client từ chối kết nối (exit code ≠ 0) với lỗi SSL CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate.",
            ],
            [
                "Test 2b\n(Negative)",
                "Kiểm tra hành vi khi Client không nạp Root CA nội bộ (dùng OS Trust Store).",
                "Server: --tls (server.crt).\nClient: --tls --ca-cert none.",
                "Client từ chối kết nối (exit code ≠ 0) do Flower-Root-CA không nằm trong kho tin cậy hệ điều hành.",
            ],
            [
                "Test 2c\n(Negative)",
                "Chống lợi dụng chứng chỉ hợp lệ của tên miền khác (Hostname/SAN Mismatch).",
                "Server: --tls --cert server_bad_san.crt (ký bởi CA thật!).\nClient: --tls --ca-cert ca.crt.",
                "Client từ chối kết nối (exit code ≠ 0) với lỗi UNAUTHENTICATED: Hostname Verification Check failed.",
            ],
            [
                "Test 2d\n(Negative)",
                "Chống hạ cấp kết nối từ Client không mã hóa tới Server TLS.",
                "Server: --tls (server.crt).\nClient: không truyền --tls (Plaintext).",
                "Server đóng phiên TCP ngay lập tức; Client thoát lỗi (exit code ≠ 0, End of TCP stream).",
            ],
            [
                "Test 3a/3b\n(Network)",
                "Định lượng tính bí mật gói tin trên Wireshark/TShark 5.0.0 (No-TLS vs TLS).",
                "Chạy 2 Client × 3 vòng FL ở cả 2 chế độ, bắt gói trên Npcap Loopback tcp port 8080.",
                "Test 3a (No-TLS): thấy HTTP/2/gRPC và chuỗi CLIENT_0_SECRET_METRICS_DEMO.\nTest 3b (TLS): 0 gói văn bản rõ, toàn bộ là TLSv1.3 Application Data.",
            ],
            [
                "Test 4\n(Perf)",
                "Đánh giá tác động của TLS lên độ chính xác mô hình và thời gian huấn luyện.",
                "Chạy xen kẽ 3 lần No-TLS và 3 lần TLS (mỗi lần 5 vòng × 2 Client).",
                "Độ chính xác và Log Loss giữa 2 chế độ trùng khớp 100%; overhead thời gian nhỏ, chấp nhận được cho thực tế.",
            ],
        ],
        caption="Bảng 11. Ma trận thiết kế 7 kịch bản kiểm thử thực nghiệm bảo mật và hiệu năng.",
        col_widths=[2.1, 3.6, 4.7, 5.6],
        font_pt=9.2,
    )
