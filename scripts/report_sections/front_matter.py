"""Front matter: List of Figures/Tables, Abbreviations, Abstract (VN/EN), and Group 10 Task Allocation."""

from __future__ import annotations

import docx
from .doc_helpers import add_body_p, add_bullet, add_heading, add_styled_table


def append_front_matter(doc: docx.Document) -> None:
    # =========================================================================
    # DANH SÁCH HÌNH, BẢNG
    # =========================================================================
    add_heading(doc, "DANH SÁCH HÌNH, BẢNG", level=1, page_break_before=True)
    add_body_p(doc, "Danh sách hình minh họa trong báo cáo:", space_after=2.5)
    for fig_item in [
        "Hình 1. Mô hình chuỗi tin cậy PKI (X.509v3) và liên kết định danh khóa SKI/AKI trích xuất từ OpenSSL 3.2.1.",
        "Hình 2. Kiến trúc hệ thống giao tiếp an toàn trong Flower (Federated Learning) với OpenSSL TLS 1.3.",
        "Hình 3. Quy trình bắt tay TLS 1.3 (1-RTT) và xác thực chứng chỉ X.509v3 trong Flower.",
        "Hình 4. Minh chứng OpenSSL 3.2.1: Xác minh chứng chỉ X.509v3 và bắt tay TLS 1.3 (Thực nghiệm 1).",
        "Hình 5. Minh chứng 4 kịch bản kiểm thử âm tính chống giả mạo và hạ cấp giao thức (Thực nghiệm 2).",
        "Hình 6. So sánh phân tích gói tin Wireshark/TShark 5.0.0 giữa chế độ No-TLS và TLS 1.3 (Thực nghiệm 3).",
        "Hình 7. Thống kê định lượng gói tin và chi phí băng thông thực tế từ TShark io,phs (No-TLS vs TLS 1.3).",
        "Hình 8. Biểu đồ so sánh thời gian thực thi và độ chính xác mô hình giữa No-TLS và TLS 1.3 (Thực nghiệm 4).",
        "Hình 9. Lộ trình nâng cấp kiến trúc bảo mật phòng thủ theo chiều sâu (Defense-in-Depth) cho Flower.",
    ]:
        add_bullet(doc, "", fig_item, space_after=1.8)

    add_body_p(doc, "Danh sách bảng biểu trong báo cáo:", space_after=2.5)
    for tbl_item in [
        "Bảng 1. Danh mục các thuật ngữ và từ viết tắt chuyên ngành sử dụng trong báo cáo.",
        "Bảng 2. Bảng phân công nhiệm vụ thực hiện đồ án của các thành viên Nhóm 10.",
        "Bảng 3. Phân định phạm vi bảo vệ (In-Scope và Out-of-Scope) của đề tài.",
        "Bảng 4. So sánh kiến trúc Python gRPC API trực tiếp và Flower SuperLink/SuperNode.",
        "Bảng 5. Ma trận phân tích mô hình mối đe dọa STRIDE trên kênh truyền Flower No-TLS và đối sách TLS 1.3.",
        "Bảng 6. So sánh các giải pháp bảo vệ kênh truyền mạng cho hệ thống Học liên kết.",
        "Bảng 7. Đặc tả các phần mở rộng (Extensions) X.509v3 và hành vi kiểm tra của gRPC/BoringSSL.",
        "Bảng 8. So sánh chi tiết kiến trúc và tính năng mật mã giữa TLS 1.2 và TLS 1.3 (RFC 8446).",
        "Bảng 9. Danh mục 4 bộ chứng chỉ X.509v3 và thông số định danh thực tế trong đồ án.",
        "Bảng 10. Thống kê phân bố nhãn tập dữ liệu Iris trên các phân vùng huấn luyện và kiểm thử.",
        "Bảng 11. Ma trận thiết kế 7 kịch bản kiểm thử thực nghiệm bảo mật và hiệu năng.",
        "Bảng 12. Cấu hình môi trường phần mềm, thư viện và công cụ thực nghiệm.",
        "Bảng 13. Danh mục tham số dòng lệnh (CLI) của Flower Server và Flower Client.",
        "Bảng 14. Tổng hợp kết quả 4 kịch bản kiểm thử âm tính (Test 2a, 2b, 2c, 2d).",
        "Bảng 15. Đối chiếu cấu trúc giải mã byte gói tin #81 (No-TLS) và gói tin #98 (TLS 1.3).",
        "Bảng 16. Thống kê phân cấp giao thức (TShark io,phs) và chi phí lưu lượng băng thông thực tế.",
        "Bảng 17. Kết quả đo hiệu năng và độ chính xác giữa chế độ No-TLS và TLS 1.3 (3 lần × 5 vòng).",
    ]:
        add_bullet(doc, "", tbl_item, space_after=1.4)

    # =========================================================================
    # DANH MỤC TỪ VIẾT TẮT (fits cleanly on 1 single full page)
    # =========================================================================
    add_heading(doc, "DANH MỤC THUẬT NGỮ VÀ TỪ VIẾT TẮT", level=1, page_break_before=True)
    add_body_p(
        doc,
        "Bảng 1 tổng hợp các thuật ngữ và từ viết tắt tiếng Anh chuẩn hóa cùng nghĩa tiếng Việt chuyên ngành sử dụng xuyên suốt báo cáo.",
        space_after=3.0,
    )
    add_styled_table(
        doc,
        headers=["Từ viết tắt", "Thuật ngữ tiếng Anh đầy đủ", "Giải nghĩa chuyên ngành"],
        rows=[
            ["AEAD", "Authenticated Encryption with Associated Data", "Mã hóa có xác thực kèm dữ liệu liên kết, bảo vệ đồng thời tính bí mật và toàn vẹn."],
            ["AKI / SKI", "Authority / Subject Key Identifier", "Mã định danh khóa của tổ chức ký (CA) và của chủ thể chứng chỉ trong X.509v3."],
            ["ALPN", "Application-Layer Protocol Negotiation", "Phần mở rộng TLS đàm phán giao thức tầng ứng dụng (ví dụ h2 cho HTTP/2)."],
            ["CA", "Certificate Authority", "Tổ chức chứng thực số chịu trách nhiệm ký phát hành và quản lý chứng chỉ số."],
            ["CIA", "Confidentiality, Integrity, Availability", "Bộ ba thuộc tính an toàn thông tin: Bí mật, Toàn vẹn và Sẵn sàng."],
            ["CN / DN", "Common Name / Distinguished Name", "Tên định danh chung và tên phân biệt đầy đủ của thực thể trong X.509."],
            ["CRL / OCSP", "Certificate Revocation List / OCSP", "Danh sách và giao thức kiểm tra trạng thái thu hồi chứng chỉ số trực tuyến."],
            ["CSR", "Certificate Signing Request", "Yêu cầu ký chứng chỉ chứa khóa công khai và định danh gửi tới CA."],
            ["DP", "Differential Privacy", "Quyền riêng tư vi phân — thêm nhiễu toán học chống suy diễn dữ liệu huấn luyện."],
            ["ECDHE", "Elliptic Curve Diffie-Hellman Ephemeral", "Trao đổi khóa Diffie-Hellman tạm thời trên đường cong Elliptic tạo tính PFS."],
            ["EKU", "Extended Key Usage", "Phần mở rộng giới hạn mục đích sử dụng khóa công khai (serverAuth, clientAuth)."],
            ["FedAvg", "Federated Averaging", "Thuật toán tổng hợp trung bình có trọng số tiêu chuẩn trong Học liên kết."],
            ["FL", "Federated Learning", "Học liên kết — học máy phân tán không tập trung dữ liệu thô về máy chủ."],
            ["gRPC", "gRPC Remote Procedure Call", "Khung gọi thủ tục từ xa hiệu năng cao hoạt động trên HTTP/2 và Protobuf."],
            ["HKDF", "HMAC-based Key Derivation Function", "Hàm dẫn xuất khóa mật mã dựa trên HMAC dùng trong Key Schedule TLS 1.3."],
            ["MITM", "Man-in-the-Middle", "Tấn công xen giữa nhằm nghe lén, chặn bắt hoặc sửa đổi lưu lượng mạng."],
            ["mTLS", "Mutual Transport Layer Security", "TLS xác thực hai chiều: cả Client và Server đều xác minh chứng chỉ của nhau."],
            ["PEM", "Privacy-Enhanced Mail", "Định dạng mã hóa Base64 có tiêu đề BEGIN/END dùng lưu trữ chứng chỉ và khóa."],
            ["PFS", "Perfect Forward Secrecy", "Tính bí mật hoàn hảo về phía trước, bảo vệ phiên cũ dù khóa dài hạn bị lộ."],
            ["PKI", "Public Key Infrastructure", "Hạ tầng khóa công khai gồm CA, chính sách, công cụ và chứng chỉ số."],
            ["RSA-PSS", "RSA Probabilistic Signature Scheme", "Lược đồ chữ ký số RSA ngẫu nhiên an toàn mạnh, bắt buộc trong TLS 1.3."],
            ["SAN", "Subject Alternative Name", "Trường tên thay thế (DNS, IP) bắt buộc xác thực máy chủ trong gRPC/TLS."],
            ["SecAgg", "Secure Aggregation", "Tổng hợp mật mã giúp Server chỉ thấy tổng trọng số mà không biết từng Client."],
            ["TLS", "Transport Layer Security", "Giao thức bảo mật tầng vận chuyển bảo vệ kênh truyền trên nền TCP/IP."],
        ],
        caption="Bảng 1. Danh mục các thuật ngữ và từ viết tắt chuyên ngành sử dụng trong báo cáo.",
        col_widths=[2.4, 5.7, 7.9],
        font_pt=8.4,
    )

    # =========================================================================
    # TÓM TẮT & PHÂN CÔNG THỰC HIỆN (fits cleanly on 1 single full page)
    # =========================================================================
    add_heading(doc, "TÓM TẮT", level=1, page_break_before=True)
    add_body_p(
        doc,
        "Học liên kết (Federated Learning – FL) cho phép nhiều máy khách (Clients) cộng tác huấn luyện chung một mô hình trí tuệ nhân tạo dưới sự điều phối của máy chủ (Server) mà không cần chuyển dữ liệu thô ra khỏi biên thiết bị. Tuy nhiên, ở chế độ phát triển mặc định (No-TLS) của framework Flower, toàn bộ kênh gRPC/HTTP2 mang theo trọng số mô hình và chỉ số đánh giá đều truyền dưới dạng văn bản rõ, phơi bày hệ thống trước nguy cơ nghe lén thụ động (Passive Sniffing), suy ngược dữ liệu từ gradient, sửa đổi trọng số (Active MITM) và giả mạo máy chủ (Rogue Server).",
        space_after=3.0,
    )
    add_body_p(
        doc,
        "Trong đồ án môn Nhập môn bảo đảm An Toàn Thông Tin (IE105) dưới sự hướng dẫn của PGS.TS. Nguyễn Tấn Cầm, Nhóm 10 nghiên cứu cơ sở mật mã học của PKI, X.509v3 và TLS 1.3 (RFC 8446), từ đó thiết kế, triển khai và kiểm chứng giải pháp giao tiếp an toàn cho Flower bằng OpenSSL 3.2.1. Các kết quả chính gồm: (1) xây dựng hạ tầng PKI tự ký với Root CA (RSA 4096-bit, CA:TRUE, pathlen:0) và 4 bộ chứng chỉ X.509v3 (SAN, EKU=serverAuth, SKI/AKI liên kết chặt chẽ); (2) tích hợp Server-side TLS 1.3 vào Flower Server/Client huấn luyện LogisticRegression trên tập Iris (StratifiedKFold); (3) vượt qua 7/7 kịch bản kiểm thử gồm bắt tay TLS 1.3 (TLS_CHACHA20_POLY1305_SHA256, X25519, RSA-PSS, Verify return code: 0), chặn đứng 4/4 kịch bản âm tính (Fake CA, OS Store, Bad SAN, Plaintext downgrade), giải phẫu byte gói tin Wireshark/TShark 5.0.0 (6 gói lộ rõ → 0 gói dưới TLS 1.3), và benchmark xác nhận giữ nguyên 100% độ chính xác (93.33%, Log Loss = 0.2239) với overhead không đáng kể.",
        space_after=3.0,
    )
    add_body_p(
        doc,
        "Abstract: Default development deployments of Flower (Federated Learning) transmit gRPC/HTTP2 model weights and metrics in plaintext. This project designs, implements, and empirically verifies a Server-side TLS 1.3 architecture for Flower using OpenSSL 3.2.1. We establish a self-signed X.509v3 PKI (4096-bit RSA Root CA with pathlen:0 and 2048-bit Server cert enforcing SAN/EKU), integrate TLS into an Iris LogisticRegression FL pipeline, and validate security via openssl s_client (TLSv1.3, X25519, ChaCha20-Poly1305, Verify return code: 0), four automated negative tests (100% rejection), byte-level Wireshark/TShark 5.0.0 packet dissections (6 plaintext leaked frames vs. 0 under TLS 1.3), and repeated runtime benchmarks confirming identical 93.33% model accuracy with negligible overhead.",
        space_after=4.5,
    )

    add_body_p(doc, "Phân công nhiệm vụ các thành viên Nhóm 10:", space_after=2.5)
    add_styled_table(
        doc,
        headers=["STT", "Họ và tên", "MSSV", "Vai trò", "Phạm vi công việc phụ trách"],
        rows=[
            ["1", "Ngô Gia Thịnh", "24521687", "Trưởng nhóm", "Điều phối tiến độ, thiết kế kiến trúc, phân tích lý thuyết PKI/TLS 1.3, rà soát báo cáo và thuyết trình (Slide 1–6)."],
            ["2", "Võ Đình Tân", "24521588", "Thành viên", "Triển khai OpenSSL PKI, tích hợp TLS Flower Server/Client, thực thi kiểm thử/Wireshark/Benchmark và thuyết trình (Slide 7–12)."],
            ["3", "Châu Phước Thọ", "24521714", "Thành viên", "Phân tích mô hình đe dọa STRIDE, chuẩn bị dữ liệu Iris StratifiedKFold, xây dựng kịch bản kiểm thử âm tính và tổng hợp bảng biểu."],
            ["4", "Trần Minh Thuận", "24521746", "Thành viên", "Quản lý GitHub, tự động hóa script đóng gói an toàn, biên tập hình ảnh, phụ lục log thực nghiệm và dựng video demo."],
        ],
        caption="Bảng 2. Bảng phân công nhiệm vụ thực hiện đồ án của các thành viên Nhóm 10.",
        col_widths=[1.0, 3.1, 2.0, 2.2, 7.7],
        font_pt=8.8,
    )
