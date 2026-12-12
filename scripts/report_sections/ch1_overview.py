"""Chapter I: Overview, Problem Statement, Federated Learning / Flower, and STRIDE Threat Model."""

from __future__ import annotations

import docx
from .doc_helpers import (
    add_body_p,
    add_bullet,
    add_callout_box,
    add_formula_box,
    add_heading,
    add_styled_table,
)


def append_chapter1(doc: docx.Document) -> None:
    add_heading(doc, "CHƯƠNG I. TỔNG QUAN VÀ MÔ HÌNH MỐI ĐE DỌA", level=1, page_break_before=True)

    # 1. Đặt vấn đề và Lý do chọn đề tài
    add_heading(doc, "1. Đặt vấn đề và Lý do chọn đề tài", level=2)
    add_body_p(
        doc,
        "Trong kỷ nguyên dữ liệu lớn và trí tuệ nhân tạo, mô hình học máy tập trung truyền thống (Centralized Machine Learning) yêu cầu thu thập toàn bộ dữ liệu thô từ các thiết bị đầu cuối, bệnh viện, ngân hàng hoặc tổ chức đối tác về một trung tâm dữ liệu duy nhất để huấn luyện. Cách tiếp cận này ngày càng bộc lộ nhiều rào cản pháp lý và rủi ro an toàn thông tin nghiêm trọng: nguy cơ rò rỉ dữ liệu nhạy cảm trên diện rộng khi máy chủ trung tâm bị xâm nhập, chi phí băng thông khổng lồ khi truyền tải kho dữ liệu thô, cũng như các quy định bảo vệ dữ liệu cá nhân ngày càng chặt chẽ như Quy định chung về bảo vệ dữ liệu của Liên minh châu Âu (GDPR), Đạo luật HIPAA trong y tế Hoa Kỳ và Nghị định 13/2023/NĐ-CP về bảo vệ dữ liệu cá nhân tại Việt Nam.",
    )
    add_body_p(
        doc,
        "Để giải quyết bài toán huấn luyện mô hình phân tán mà không vi phạm chủ quyền dữ liệu, Học liên kết (Federated Learning – FL) do McMahan và các cộng sự đề xuất năm 2017 đã trở thành một hướng tiếp cận đột phá. Thay vì gom dữ liệu thô lên đám mây, FL đưa mô hình xuống tận nơi lưu trữ dữ liệu cục bộ trên các máy khách (Clients), thực hiện huấn luyện tại chỗ rồi chỉ gửi các cập nhật tham số mô hình (trọng số weights hoặc đạo hàm gradients) cùng chỉ số đánh giá (metrics) lên máy chủ điều phối (Server) để tổng hợp.",
    )
    add_body_p(
        doc,
        "Trong hệ sinh thái mã nguồn mở hiện nay, Flower (flwr) là một trong những framework Học liên kết được ưa chuộng hàng đầu nhờ thiết kế thân thiện, khả năng mở rộng lên hàng nghìn nút mạng và tính độc lập với thư viện học máy nền (hỗ trợ đồng thời PyTorch, TensorFlow, scikit-learn, XGBoost). Tuy nhiên, một thực tế an ninh mạng rất dễ bị bỏ qua trong quá trình phát triển và thử nghiệm là chế độ giao tiếp mặc định của Flower hoạt động ở trạng thái không mã hóa (insecure / No-TLS) trên giao thức gRPC/HTTP2. Nghịch lý ở đây là dù dữ liệu thô không rời khỏi Client, toàn bộ trọng số mô hình, tên trường siêu dữ liệu (metadata), cấu trúc RPC và chỉ số độ chính xác vẫn di chuyển qua mạng dưới dạng văn bản rõ (plaintext).",
    )
    add_body_p(
        doc,
        "Các nghiên cứu bảo mật học máy hiện đại như Deep Leakage from Gradients (Zhu et al., 2019) đã chứng minh rằng kẻ tấn công chỉ cần nghe lén được vector trọng số hoặc gradient trao đổi giữa Client và Server là có thể tái tạo ngược lại dữ liệu huấn luyện gốc với độ chính xác đáng báo động. Nghiêm trọng hơn, trên một kênh truyền không được xác thực và bảo vệ toàn vẹn, kẻ tấn công mạng có thể giả mạo Flower Server để đánh cắp mô hình (Rogue Server) hoặc sửa đổi trọng số ngay trên đường truyền (Active MITM) nhằm phá hoại sự hội tụ của mô hình toàn cục. Chính vì vậy, việc nghiên cứu và triển khai bài bản giải pháp bảo mật kênh truyền bằng OpenSSL và giao thức TLS 1.3 cho hệ thống Flower là hết sức cấp thiết, đồng thời kết nối trực tiếp lý thuyết cốt lõi của môn Nhập môn bảo đảm An Toàn Thông Tin (IE105) vào một bài toán thực tiễn hiện đại.",
    )

    # 2. Mục tiêu, Đối tượng và Phạm vi nghiên cứu
    add_heading(doc, "2. Mục tiêu, Đối tượng và Phạm vi nghiên cứu", level=2)

    add_heading(doc, "2.1. Mục tiêu nghiên cứu", level=3)
    add_body_p(
        doc,
        "Đồ án đặt ra bốn mục tiêu cụ thể, có thể kiểm chứng định lượng và tái lập hoàn toàn bằng thực nghiệm:",
    )
    add_bullet(
        doc,
        "Mục tiêu 1 — Hệ thống hóa nền tảng mật mã và PKI: ",
        "Phân tích sâu các cơ chế bảo mật đằng sau TLS 1.3 (RFC 8446), chứng chỉ số X.509v3 (RFC 5280), quy tắc khớp danh tính máy chủ SAN (RFC 6125) và kiến trúc truyền thông gRPC/HTTP2 của Flower.",
    )
    add_bullet(
        doc,
        "Mục tiêu 2 — Xây dựng hạ tầng PKI tự ký chuẩn mực bằng OpenSSL 3.2.1: ",
        "Tự động hóa quy trình sinh khóa, phát hành chứng chỉ Root CA (RSA 4096-bit, CA:TRUE, pathlen:0), chứng chỉ Flower Server chuẩn (RSA 2048-bit, SAN, EKU=serverAuth) và bộ chứng chỉ kiểm thử âm tính (Fake CA, Bad SAN), kèm kiểm soát chặt chẽ an toàn khóa bí mật.",
    )
    add_bullet(
        doc,
        "Mục tiêu 3 — Tích hợp TLS 1.3 vào ứng dụng Flower hoàn chỉnh: ",
        "Xây dựng cặp ứng dụng Flower Server và Flower Client huấn luyện mô hình Logistic Regression trên tập dữ liệu Iris phân hoạch phân tầng, cho phép bật/tắt cờ --tls và tùy biến chứng chỉ CA linh hoạt qua dòng lệnh.",
    )
    add_bullet(
        doc,
        "Mục tiêu 4 — Kiểm chứng thực nghiệm đa chiều: ",
        "Xác nhận bắt tay TLS 1.3 qua openssl s_client, kiểm chứng hệ thống chặn đứng 4/4 kịch bản tấn công âm tính, bắt và giải phẫu gói tin thực tế trên Npcap Loopback bằng Wireshark/TShark 5.0.0 (so sánh trực tiếp No-TLS vs TLS 1.3), và đo đạc chi phí hiệu năng lẫn băng thông.",
    )

    add_heading(doc, "2.2. Đối tượng và Phạm vi bảo vệ của đồ án", level=3)
    add_body_p(
        doc,
        "Trong kỹ nghệ an toàn thông tin, việc xác định rõ biên giới tin cậy (Trust Boundary) và phạm vi bảo vệ (In-Scope vs. Out-of-Scope) là nguyên tắc tiên quyết để đánh giá trung thực hiệu quả của một cơ chế phòng thủ. Đồ án tập trung triển khai kiến trúc Server-side TLS (1-way TLS) nhằm bảo vệ dữ liệu đang truyền trên mạng (Data in Transit). Bảng 3 phân định rõ các mối đe dọa nằm trong và ngoài phạm vi bảo vệ của đồ án.",
    )
    add_styled_table(
        doc,
        headers=["Phân loại", "Hạng mục / Mối đe dọa", "Trạng thái trong đồ án", "Cơ chế xử lý hoặc Hướng mở rộng"],
        rows=[
            ["Trong phạm vi\n(In-Scope)", "Nghe lén lưu lượng mạng (Passive Sniffing / Wireshark)", "Bảo vệ hoàn toàn", "Mã hóa AEAD TLS 1.3 (TLS_CHACHA20_POLY1305_SHA256) trên toàn bộ kênh gRPC."],
            ["Trong phạm vi\n(In-Scope)", "Tấn công xen giữa sửa đổi trọng số (Active MITM Tampering)", "Bảo vệ hoàn toàn", "Thẻ xác thực Poly1305 (128-bit) hủy bỏ tức thì gói tin bị thay đổi."],
            ["Trong phạm vi\n(In-Scope)", "Giả mạo Flower Server (Rogue Server / DNS Spoofing)", "Bảo vệ hoàn toàn", "Xác thực chuỗi chứng chỉ Root CA + SAN + EKU=serverAuth + RSA-PSS."],
            ["Trong phạm vi\n(In-Scope)", "Hạ cấp kết nối về không mã hóa (Plaintext Downgrade)", "Bảo vệ hoàn toàn", "Flower Server TLS từ chối kết nối plaintext; Client đặt insecure=False."],
            ["Trong phạm vi\n(In-Scope)", "Giải mã hồi tố phiên cũ khi khóa server.key bị lộ", "Bảo vệ hoàn toàn", "Trao đổi khóa tạm X25519 (ECDHE) mang lại Perfect Forward Secrecy (PFS)."],
            ["Ngoài phạm vi\n(Out-of-Scope)", "Client giả mạo tham gia mạng lưới FL (Rogue Client)", "Phân tích hướng mở rộng", "Cần nâng cấp lên Mutual TLS (mTLS) hoặc Flower SuperNode ECDSA Auth."],
            ["Ngoài phạm vi\n(Out-of-Scope)", "Máy chủ tò mò (Honest-but-Curious Server) suy diễn dữ liệu", "Phân tích hướng mở rộng", "Cần kết hợp Secure Aggregation (SecAgg) và Differential Privacy (DP)."],
            ["Ngoài phạm vi\n(Out-of-Scope)", "Client hợp lệ gửi trọng số bẩn (Byzantine / Model Poisoning)", "Phân tích hướng mở rộng", "Cần thuật toán tổng hợp bền vững (Krum, Trimmed Mean, Median)."],
        ],
        caption="Bảng 3. Phân định phạm vi bảo vệ (In-Scope và Out-of-Scope) của đề tài.",
        col_widths=[2.5, 4.7, 3.0, 5.8],
        font_pt=9.8,
    )

    # 3. Tổng quan về Học liên kết (Federated Learning) và Framework Flower
    add_heading(doc, "3. Tổng quan về Học liên kết (Federated Learning) và Framework Flower", level=2)

    add_heading(doc, "3.1. Nguyên lý hoạt động và công thức toán học của thuật toán FedAvg", level=3)
    add_body_p(
        doc,
        "Học liên kết được phân thành ba nhóm chính dựa trên cấu trúc phân bố không gian đặc trưng và mẫu dữ liệu giữa các bên tham gia: (1) Học liên kết theo chiều ngang (Horizontal Federated Learning – HFL), nơi các máy khách có cùng không gian đặc trưng nhưng tập người dùng/mẫu khác nhau — đây cũng là mô hình phổ biến nhất và được triển khai trong đồ án này; (2) Học liên kết theo chiều dọc (Vertical Federated Learning – VFL), nơi các tổ chức giữ các nhóm đặc trưng khác nhau cho cùng một tập thực thể; và (3) Học chuyển giao liên kết (Federated Transfer Learning – FTL) áp dụng khi cả không gian mẫu lẫn đặc trưng đều ít trùng lặp.",
    )
    add_body_p(
        doc,
        "Về mặt toán học, xét một hệ thống HFL gồm K máy khách (trong thực nghiệm đồ án K = 2), mỗi máy khách k sở hữu tập dữ liệu cục bộ D_{k} với kích thước n_{k} = |D_{k}| và tổng số mẫu huấn luyện toàn hệ thống là n = ∑ n_{k}. Mục tiêu của Học liên kết là tìm vector tham số mô hình toàn cục w nhằm cực tiểu hóa hàm mất mát trung bình có trọng số:",
        parse_sub_sup=True,
    )
    add_formula_box(
        doc,
        [
            "min_{w}  F(w)  =  ∑_{k=1}^{K}  (n_{k} / n) · F_{k}(w)",
            "w^{(t+1)}  =  ∑_{k=1}^{K}  (n_{k} / n) · w_{k}^{(t+1)}",
        ],
        note="Công thức (1) & (2): Hàm mục tiêu toàn cục và quy tắc cập nhật trọng số của thuật toán Federated Averaging (FedAvg).",
    )
    add_body_p(
        doc,
        "Ở mỗi vòng giao tiếp toàn cục t (Global Round t = 1, 2, ..., T), quy trình huấn luyện FedAvg diễn ra tuần tự qua 4 pha trao đổi mạng bắt buộc:",
    )
    add_bullet(doc, "Pha 1 — Phát tán mô hình (Broadcast / Configure Fit): ", "Flower Server chọn tập con các Client sẵn sàng và gửi xuống bộ tham số toàn cục hiện tại w^{(t)} cùng cấu hình huấn luyện (config).", parse_sub_sup=True)
    add_bullet(doc, "Pha 2 — Huấn luyện cục bộ (Local Training): ", "Mỗi Client k nạp w^{(t)} vào mô hình cục bộ và tối ưu trên tập dữ liệu riêng D_{k} để thu được bộ tham số mới w_{k}^{(t+1)}, không hề chia sẻ bất kỳ bản ghi dữ liệu thô nào ra ngoài.", parse_sub_sup=True)
    add_bullet(doc, "Pha 3 — Tải lên cập nhật & Tổng hợp (Upload & Aggregation): ", "Mỗi Client gửi trả bộ (w_{k}^{(t+1)}, n_{k}, metrics) qua kênh gRPC về Server. Server tính trung bình có trọng số theo Công thức (2) để tạo ra mô hình toàn cục mới w^{(t+1)}.", parse_sub_sup=True)
    add_bullet(doc, "Pha 4 — Đánh giá phân tán (Distributed Evaluation): ", "Server phát tán w^{(t+1)} xuống các Client để tính hàm mất mát (Log Loss) và độ chính xác (Accuracy) trên tập kiểm thử, sau đó tổng hợp thành chỉ số toàn cục của vòng t.", parse_sub_sup=True)
    add_body_p(
        doc,
        "Từ quy trình 4 pha trên có thể thấy rõ bề mặt tấn công mạng (Network Attack Surface): ở Pha 1, Pha 3 và Pha 4, toàn bộ ma trận trọng số (coef_, intercept_), số lượng mẫu n_{k} và từ điển metrics đều đi qua mạng TCP/IP. Do đó, bảo vệ kênh truyền giữa Client và Server là lớp phòng thủ nền tảng không thể thiếu trước khi bàn tới các lớp bảo mật nâng cao hơn.",
        parse_sub_sup=True,
    )

    add_heading(doc, "3.2. Kiến trúc truyền thông của Framework Flower (flwr 1.46.0)", level=3)
    add_body_p(
        doc,
        "Flower (phiên bản thực nghiệm flwr 1.46.0 kết hợp grpcio 1.86.0) sử dụng giao thức gRPC xây dựng trên nền HTTP/2 và định dạng tuần tự hóa nhị phân Protocol Buffers (Protobuf) nhằm đạt hiệu năng truyền tải cao, hỗ trợ ghép kênh đa luồng (multiplexing) trên một kết nối TCP duy nhất và truyền luồng hai chiều (Bidirectional Streaming). Cụ thể, trong phiên huấn luyện thực tế ghi nhận trên Wireshark, mỗi Client mở một phiên RPC duy trì liên tục tới đường dẫn POST /flwr.proto.FlowerService/Join để nhận lệnh huấn luyện/đánh giá từ Server và trả kết quả về.",
    )
    add_body_p(
        doc,
        "Trong hệ sinh thái Flower hiện đại, nhà phát triển cung cấp hai mô hình vận hành chính là Python gRPC API trực tiếp và Kiến trúc Deployment (SuperLink/SuperNode). Bảng 4 so sánh đặc điểm của hai mô hình và giải thích lý do lựa chọn trong đồ án.",
    )
    add_styled_table(
        doc,
        headers=["Tiêu chí so sánh", "Python gRPC API trực tiếp\n(start_server / start_client)", "Deployment Engine hiện đại\n(flower-superlink / flower-supernode)"],
        rows=[
            ["Cách khởi chạy", "Chạy trực tiếp qua Python module (src.server, src.client).", "Tách rời hạ tầng SuperLink (Server), SuperNode (Client) và ServerApp/ClientApp."],
            ["Cấu hình TLS Server", "Truyền tuple PEM (ca_bytes, cert_bytes, key_bytes) vào tham số certificates.", "Truyền qua cờ CLI: --ssl-ca-certfile, --ssl-certfile, --ssl-keyfile."],
            ["Cấu hình TLS Client", "Truyền ca_bytes vào root_certificates và đặt insecure=False.", "Truyền qua cờ CLI: --root-certificates (mặc định bật TLS nếu không có --insecure)."],
            ["Xác thực Client", "Mặc định 1-way Server-side TLS (mở rộng mTLS qua Envoy/Nginx hoặc custom gRPC).", "Hỗ trợ cơ chế SuperNode Authentication tích hợp bằng cặp khóa công khai ECDSA."],
            ["Tính tương thích PKI", "Dùng bộ chứng chỉ X.509v3 chuẩn OpenSSL (SAN + EKU=serverAuth).", "Dùng CHUNG hoàn toàn cùng bộ chứng chỉ X.509v3 chuẩn OpenSSL của đồ án."],
            ["Phù hợp với đồ án IE105", "Rất cao: dễ kiểm soát cờ --tls, cô lập lỗi gRPC cho 4 ca kiểm thử âm tính và bắt gói trực quan trên 1 cổng 8080.", "Phù hợp cho triển khai production phân tán đa máy chủ / Docker / Kubernetes."],
        ],
        caption="Bảng 4. So sánh kiến trúc Python gRPC API trực tiếp và Flower SuperLink/SuperNode.",
        col_widths=[3.4, 6.3, 6.3],
        font_pt=9.6,
    )

    # 4. Phân tích Mô hình mối đe dọa (Threat Model) theo khung STRIDE
    add_heading(doc, "4. Phân tích Mô hình mối đe dọa (Threat Model) theo khung STRIDE", level=2)

    add_heading(doc, "4.1. Đặc tả năng lực kẻ tấn công (Dolev-Yao Network Attacker)", level=3)
    add_body_p(
        doc,
        "Để đánh giá bảo mật theo phương pháp chuẩn mực học thuật, đồ án mô hình hóa kẻ tấn công theo chuẩn Dolev-Yao trên kênh truyền mạng. Kẻ tấn công được giả định có toàn quyền kiểm soát môi trường mạng nằm giữa Flower Client và Flower Server (ví dụ cùng mạng LAN công cộng, bộ định tuyến trung gian bị chiếm quyền, hoặc thực hiện tấn công ARP Spoofing / DNS Poisoning). Cụ thể, kẻ tấn công có các năng lực sau:",
    )
    add_bullet(doc, "Nghe lén thụ động (Eavesdrop): ", "Bắt giữ và lưu trữ toàn bộ gói tin đi qua cổng TCP 8080 bằng công cụ như Wireshark, tcpdump hoặc TShark.")
    add_bullet(doc, "Chặn bắt và sửa đổi chủ động (Intercept & Modify): ", "Chặn gói tin gRPC giữa chừng, chỉnh sửa nội dung payload Protobuf (ví dụ thay đổi giá trị ma trận trọng số hoặc chỉ số accuracy) rồi chuyển tiếp cho bên nhận.")
    add_bullet(doc, "Mạo danh và phát lại (Impersonate & Replay): ", "Dựng một Flower Server giả mạo trên địa chỉ đích, phát chứng chỉ giả tự ký bằng một CA không tin cậy (như fake_ca.crt), hoặc cố gắng ép kết nối hạ cấp về văn bản rõ.")
    add_body_p(
        doc,
        "Ngược lại, kẻ tấn công không có khả năng phá vỡ các bài toán mật mã học chuẩn (như phân tích thừa số RSA 2048/4096-bit, giải bài toán logarit rời rạc trên Curve25519 hay giả mạo thẻ xác thực Poly1305) và không chiếm quyền thực thi trực tiếp trên hệ điều hành của Server hoặc Client hợp lệ (nơi lưu giữ khóa riêng ca.key và server.key).",
    )

    add_heading(doc, "4.2. Ma trận phân tích rủi ro theo mô hình STRIDE", level=3)
    add_body_p(
        doc,
        "Áp dụng khung phân tích mối đe dọa STRIDE của Microsoft vào kênh truyền Flower gRPC ở trạng thái mặc định (No-TLS), nhóm xác định 6 nhóm nguy cơ tương ứng và ánh xạ trực tiếp sang cơ chế phòng vệ của TLS 1.3 cùng bằng chứng kiểm thử thực nghiệm trong Bảng 5.",
    )
    add_styled_table(
        doc,
        headers=["Nhóm STRIDE", "Nguy cơ cụ thể trên Flower No-TLS", "Tác động an ninh", "Cơ chế bảo vệ của OpenSSL TLS 1.3", "Kiểm thử xác minh"],
        rows=[
            ["S — Spoofing\n(Giả mạo)", "Kẻ tấn công dựng Flower Server giả mạo tại cổng 8080 hoặc đầu độc DNS để đánh lừa Client kết nối.", "Client gửi trọng số và siêu dữ liệu mô hình về tay kẻ tấn công.", "Xác thực chứng chỉ X.509v3 ký bởi Root CA, kiểm tra SAN và chữ ký RSA-PSS.", "Test 1, Test 2a, Test 2b, Test 2c"],
            ["T — Tampering\n(Sửa đổi)", "Kẻ tấn công MITM chỉnh sửa byte trọng số coef_/intercept_ hoặc metrics trên đường truyền HTTP/2.", "Đầu độc mô hình toàn cục (Model Corruption), làm sụp đổ độ chính xác.", "Mã hóa có xác thực AEAD ChaCha20-Poly1305 (thẻ MAC 128-bit bảo vệ mọi bản ghi).", "Test 1, Test 3b (AEAD Record)"],
            ["R — Repudiation\n(Chối bỏ)", "Server có thể chối bỏ nguồn gốc phản hồi hoặc không thể truy vết phiên kết nối hợp lệ.", "Khó kiểm toán sự cố khi hệ thống FL gặp sai lệch bất thường.", "Server ký phiên bắt tay bằng khóa riêng server.key (CertificateVerify RSA-PSS) kết hợp nhật ký phiên.", "Test 1 (Peer signature RSA-PSS)"],
            ["I — Information Disclosure\n(Lộ thông tin)", "Bắt gói Wireshark đọc nguyên văn đường dẫn gRPC, tên trường client_tag, chuỗi nhạy cảm và accuracy.", "Rò rỉ cấu trúc mô hình, chỉ số nội bộ và mở đường tấn công Gradient Inversion.", "Mã hóa 100% payload gRPC/HTTP2 và cả gói Certificate trong TLS 1.3 Application Data + PFS X25519.", "Test 3a vs Test 3b (6 gói vs 0 gói)"],
            ["D — Denial of Service\n(Từ chối dịch vụ)", "Gửi lưu lượng plaintext rác hoặc ép hạ cấp giao thức gây treo kết nối ứng dụng.", "Làm gián đoạn vòng huấn luyện đồng bộ FedAvg.", "Flower Server TLS ngắt ngay kết nối sai giao thức ở tầng bắt tay (End of TCP stream); TLS 1.3 cấm renegotiation.", "Test 2d (Plaintext Downgrade)"],
            ["E — Elevation of Privilege\n(Leo thang đặc quyền)", "Client không tin cậy lợi dụng chứng chỉ CA bất kỳ hoặc chứng chỉ tên miền khác để giả làm Server điều phối.", "Chiếm quyền điều phối tiến trình huấn luyện toàn hệ thống.", "Ràng buộc CA:TRUE pathlen:0, EKU=serverAuth và đối chiếu SAN chặt chẽ.", "Test 2a, Test 2b, Test 2c"],
        ],
        caption="Bảng 5. Ma trận phân tích mô hình mối đe dọa STRIDE trên kênh truyền Flower No-TLS và đối sách TLS 1.3.",
        col_widths=[2.4, 3.8, 3.0, 4.3, 2.5],
        font_pt=9.2,
    )

    add_heading(doc, "4.3. So sánh các giải pháp bảo vệ kênh truyền cho Học liên kết", level=3)
    add_body_p(
        doc,
        "Trước khi chốt kiến trúc triển khai, nhóm đối chiếu ba giải pháp bảo vệ kênh truyền phổ biến trong thực tiễn an ninh mạng là TLS/OpenSSL tích hợp trực tiếp vào tầng ứng dụng gRPC, Mạng riêng ảo VPN/IPsec ở tầng mạng và Đường hầm SSH Tunneling. Bảng 6 tổng hợp ưu nhược điểm của từng phương án.",
    )
    add_styled_table(
        doc,
        headers=["Tiêu chí đánh giá", "TLS 1.3 / OpenSSL tích hợp Flower gRPC (Giải pháp chọn)", "VPN / IPsec (Tầng Mạng — L3)", "SSH Port Forwarding / Tunnel"],
        rows=[
            ["Phạm vi bảo vệ", "Đầu-cuối (End-to-End) từ tiến trình Client tới đúng tiến trình Flower Server.", "Chỉ bảo vệ giữa hai cổng mạng (Gateway-to-Gateway), dễ lộ trong mạng nội bộ.", "Điểm-điểm qua máy chủ SSH trung gian, khó quản trị khi nhiều Client."],
            ["Xác thực định danh dịch vụ", "Xác thực chi tiết theo tên miền/IP (SAN) và vai trò ứng dụng (EKU=serverAuth).", "Xác thực ở mức thiết bị/máy chủ mạng, không phân biệt dịch vụ cổng 8080.", "Dựa trên tài khoản SSH và host key, không theo chuẩn PKI X.509v3."],
            ["Khả năng mở rộng đa Client", "Rất cao — mọi Client chỉ cần 1 tệp ca.crt công khai, không cần đặc quyền hệ điều hành.", "Phức tạp — đòi hỏi quyền quản trị viên (Administrator/root) để cài đặt giao diện mạng ảo.", "Kém — phải cấp tài khoản SSH hoặc duy trì hàng trăm tunnel song song."],
            ["Tích hợp nguyên bản với Flower", "Hỗ trợ sẵn trong cả Python API (certificates) và SuperLink/SuperNode.", "Độc lập ngoài ứng dụng, Flower không nhận biết trạng thái mã hóa.", "Thủ công, dễ bị cấu hình nhầm hoặc đứt tunnel giữa vòng huấn luyện."],
            ["Chi phí hiệu năng", "Rất thấp (bắt tay 1-RTT, AEAD ChaCha20-Poly1305/AES-GCM).", "Trung bình (thêm chi phí đóng gói ESP/IP và chuyển ngữ cảnh kernel).", "Trung bình đến cao do thêm tiến trình trung chuyển cục bộ."],
        ],
        caption="Bảng 6. So sánh các giải pháp bảo vệ kênh truyền mạng cho hệ thống Học liên kết.",
        col_widths=[3.1, 4.7, 4.1, 4.1],
        font_pt=9.4,
    )
    add_callout_box(
        doc,
        "Nhận xét lựa chọn giải pháp",
        "Tích hợp trực tiếp TLS 1.3 bằng bộ chứng chỉ OpenSSL X.509v3 vào tầng gRPC của Flower là giải pháp tối ưu nhất cả về mặt học thuật lẫn thực tiễn sản xuất: đảm bảo bảo mật đầu-cuối (End-to-End) ở mức tiến trình, không cần quyền quản trị mạng đặc biệt trên máy khách, tương thích nguyên bản với Flower và cho phép kiểm chứng minh bạch bằng chuẩn PKI công nghiệp.",
    )
