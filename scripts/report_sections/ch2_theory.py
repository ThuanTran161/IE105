"""Chapter II: Cryptography, PKI/X.509v3, and TLS 1.3 (RFC 8446) Theoretical Foundations."""

from __future__ import annotations

from pathlib import Path
import docx
from .doc_helpers import (
    add_body_p,
    add_bullet,
    add_callout_box,
    add_figure,
    add_formula_box,
    add_heading,
    add_styled_table,
)


def append_chapter2(doc: docx.Document, fig_dir: Path) -> None:
    add_heading(doc, "CHƯƠNG II. CƠ SỞ LÝ THUYẾT MẬT MÃ HỌC VÀ BẢO MẬT KÊNH TRUYỀN", level=1, page_break_before=True)
    add_body_p(
        doc,
        "Hiệu quả bảo vệ của giao thức TLS không đến từ một thuật toán đơn lẻ mà là sự kết hợp hài hòa theo kiến trúc lai (Hybrid Cryptosystem) giữa bốn trụ cột mật mã học hiện đại: mật mã khóa bất đối xứng dùng cho chữ ký số và xác thực, trao đổi khóa tạm thời trên đường cong Elliptic bảo đảm tính bí mật hoàn hảo về phía trước, mật mã đối xứng có xác thực (AEAD) tốc độ cao cho luồng dữ liệu lớn, và hàm băm mật mã kèm cơ chế dẫn xuất khóa HKDF. Chương này trình bày có hệ thống cơ sở toán học, cấu trúc hạ tầng khóa công khai PKI theo chuẩn X.509v3 (RFC 5280) và cơ chế vận hành chi tiết của giao thức TLS 1.3 (RFC 8446) trong hệ sinh thái gRPC/OpenSSL.",
    )

    # -------------------------------------------------------------------------
    # 1. Mật mã học ứng dụng trong TLS
    # -------------------------------------------------------------------------
    add_heading(doc, "1. Tổng quan Mật mã học ứng dụng trong giao thức TLS", level=2)

    add_heading(doc, "1.1. Mật mã khóa bất đối xứng RSA và lược đồ chữ ký số RSA-PSS", level=3)
    add_body_p(
        doc,
        "RSA là hệ mật khóa bất đối xứng phổ biến nhất trong hạ tầng PKI hiện hành, dựa trên độ khó tính toán của bài toán phân tích thừa số nguyên tố lớn (Integer Factorization Problem). Quá trình sinh cặp khóa RSA bắt đầu bằng việc chọn hai số nguyên tố lớn ngẫu nhiên bí mật p, q có cùng độ dài bit, tính mô-đun n = p · q và hàm Euler φ(n) = (p − 1)(q − 1). Số mũ công khai e thường được cố định là số nguyên tố Fermat e = 65537 (= 2^{16} + 1) để tối ưu tốc độ xác minh chữ ký; số mũ bí mật d được tính là nghịch đảo mô-đun của e theo φ(n).",
        parse_sub_sup=True,
    )
    add_formula_box(
        doc,
        [
            "n = p · q,    φ(n) = (p − 1)(q − 1),    d ≡ e^{−1}  (mod φ(n))",
            "Chữ ký số:  s = (Pad(H(m)))^{d} mod n   |   Xác minh:  Pad(H(m)) ≟ s^{e} mod n",
        ],
        note="Công thức (2.1): Quan hệ khóa công khai (n, e), khóa bí mật d và cơ chế ký/xác minh RSA.",
    )
    add_body_p(
        doc,
        "Trong lịch sử TLS 1.2 trở về trước, RSA từng bị sử dụng cho hai mục đích hoàn toàn khác nhau: (i) mã hóa trao đổi khóa (RSA Key Transport) và (ii) ký số chứng thực danh tính. Tuy nhiên, cơ chế RSA Key Transport với chuẩn đệm PKCS#1 v1.5 đã bộc lộ hàng loạt lỗ hổng nghiêm trọng như tấn công tiên tri đệm Bleichenbacher (1998) và biến thể ROBOT (2017), đồng thời không cung cấp tính bí mật về phía trước (PFS). Do đó, chuẩn TLS 1.3 (RFC 8446) đã loại bỏ hoàn toàn RSA Key Transport và chỉ giữ lại RSA cho mục đích chữ ký số trong hai ngữ cảnh: ký chứng chỉ X.509 (thường dùng RSASSA-PKCS1-v1_5 kết hợp SHA-256) và ký thông điệp CertificateVerify của phiên bắt tay (bắt buộc sử dụng RSASSA-PSS theo RFC 8017).",
    )
    add_body_p(
        doc,
        "Lược đồ RSA-PSS (Probabilistic Signature Scheme) vượt trội hơn PKCS#1 v1.5 nhờ bổ sung một giá trị muối ngẫu nhiên (salt) có độ dài bằng đầu ra hàm băm (32 byte với SHA-256) kết hợp hàm tạo mặt nạ MGF1 trước khi lũy thừa mô-đun. Nhờ tính xác suất này, việc ký cùng một thông điệp hai lần sẽ tạo ra hai chữ ký khác nhau hoàn toàn nhưng đều xác minh hợp lệ, đồng thời RSA-PSS sở hữu chứng minh an toàn chặt trong mô hình Random Oracle chống lại tấn công giả mạo chữ ký thích nghi (EUF-CMA). Về kích thước khóa, theo khuyến nghị NIST SP 800-57 Part 1 Rev. 5, khóa RSA 2048-bit cung cấp độ an toàn tương đương 112 bit đối xứng (phù hợp cho chứng chỉ lá Server có vòng đời 1 năm), trong khi khóa RSA 4096-bit cung cấp biên độ an toàn dài hạn cao hơn (phù hợp cho Root CA có vòng đời 10 năm như trong đồ án).",
    )

    add_heading(doc, "1.2. Trao đổi khóa Elliptic Curve X25519 (ECDHE) và tính chất PFS", level=3)
    add_body_p(
        doc,
        "Trong TLS 1.3, mọi quá trình thỏa thuận bí mật chung (Shared Secret) đều bắt buộc sử dụng giao thức trao đổi khóa tạm thời Diffie-Hellman (Ephemeral Diffie-Hellman — ECDHE hoặc FFDHE). Thuật toán được ưu tiên hàng đầu trong cả OpenSSL 3.2.1 lẫn BoringSSL (gRPC) hiện nay là X25519 (RFC 7748), hoạt động trên đường cong Montgomery Curve25519 định nghĩa trên trường hữu hạn nguyên tố F_{p} với p = 2^{255} − 19.",
        parse_sub_sup=True,
    )
    add_formula_box(
        doc,
        [
            "Curve25519:  y^{2} = x^{3} + 486662·x^{2} + x   (mod 2^{255} − 19),   điểm cơ sở G có x(G) = 9",
            "Client sinh a ∈ [0, 2^{255}), gửi A = a·G   |   Server sinh b ∈ [0, 2^{255}), gửi B = b·G",
            "Bí mật chung (Shared Secret):   S = a·B = b·A = (a·b)·G",
        ],
        note="Công thức (2.2): Giao thức trao đổi khóa tạm thời X25519 trên đường cong Curve25519 (độ dài khóa 253 bit hiệu dụng).",
    )
    add_body_p(
        doc,
        "X25519 do Daniel J. Bernstein thiết kế mang lại ba ưu điểm kỹ thuật vượt trội so với các đường cong NIST truyền thống (như P-256/secp256r1): thứ nhất, mọi phép nhân vô hướng theo thuật toán Montgomery Ladder đều chạy trong thời gian hằng số (constant-time) không phụ thuộc nhánh điều kiện, qua đó miễn nhiễm tự nhiên trước tấn công kênh kề đo thời gian (Timing Side-Channel Attacks) và phân tích bộ đệm CPU; thứ hai, tham số đường cong được xây dựng hoàn toàn minh bạch từ tối ưu toán học (“nothing-up-my-sleeve numbers”), loại bỏ nghi ngại về cửa hậu toán học; thứ ba, khóa công khai chỉ dài đúng 32 byte và tốc độ tính toán trên CPU x86-64/ARM nhanh gấp 2–3 lần so với P-256.",
    )
    add_body_p(
        doc,
        "Quan trọng hơn cả, cơ chế Ephemeral (tạm thời) tạo ra thuộc tính Bí mật hoàn hảo về phía trước (Perfect Forward Secrecy – PFS): các khóa bí mật tạm thời a và b chỉ tồn tại duy nhất trong bộ nhớ RAM của một phiên kết nối và bị hủy ngay sau khi hoàn tất dẫn xuất khóa phiên. Giả sử trong tương lai kẻ tấn công thu thập được toàn bộ tệp bản ghi mạng mã hóa (*.pcapng) suốt nhiều tháng huấn luyện Học liên kết, rồi sau đó đánh cắp được khóa riêng dài hạn server.key của Flower Server, kẻ tấn công vẫn hoàn toàn bất lực không thể giải mã bất kỳ gói tin quá khứ nào vì server.key chỉ dùng để ký xác thực danh tính chứ không tham gia tính toán bí mật chung S = (a·b)·G.",
    )

    add_heading(doc, "1.3. Mã hóa đối xứng có xác thực AEAD (ChaCha20-Poly1305 và AES-GCM)", level=3)
    add_body_p(
        doc,
        "Sau khi thống nhất khóa phiên đối xứng từ bước bắt tay, toàn bộ lưu lượng gRPC/HTTP2 chứa trọng số mô hình FL được bảo vệ bằng thuật toán AEAD (Authenticated Encryption with Associated Data – RFC 5116). Khác với các chế độ cũ trong TLS 1.2 như AES-CBC kết hợp HMAC-SHA1 theo kiểu MAC-then-Encrypt (từng chịu các lỗ hổng kinh điển như BEAST, Lucky13 và POODLE do lỗi đệm padding), mô hình AEAD thực hiện đồng thời cả hai chức năng mã hóa (Confidentiality) và tạo thẻ xác thực thông điệp (Integrity & Authenticity) trong một cấu trúc thống nhất theo nguyên lý Encrypt-then-MAC.",
    )
    add_formula_box(
        doc,
        [
            "(C, Tag) = AEAD_{Enc}(K, Nonce, Plaintext, AAD)",
            "Plaintext hoặc ⊥ (BAD_RECORD_MAC) = AEAD_{Dec}(K, Nonce, C, Tag, AAD)",
        ],
        note="Công thức (2.3): Giao diện toán học của sơ đồ AEAD với khóa K, số dùng một lần Nonce và dữ liệu liên kết AAD.",
    )
    add_body_p(
        doc,
        "Trong thực nghiệm đồ án (Test 1 bằng openssl s_client), bộ mã hóa được đàm phán giữa OpenSSL và Flower Server là TLS_CHACHA20_POLY1305_SHA256 (RFC 8439), kết hợp dòng mã ChaCha20 (khóa 256-bit, nonce 96-bit, bộ đếm khối 32-bit dựa trên các phép toán ARX: Add-Rotate-XOR chạy thuần bằng thanh ghi CPU mà không cần bảng tra cứu S-Box) cùng hàm xác thực đa thức Poly1305 tạo thẻ xác thực 128-bit (16 byte). Trong TLS 1.3, giá trị AAD (Additional Authenticated Data) chính là 5 byte tiêu đề bản ghi TLS (ví dụ 17 03 03 00 92), còn giá trị Nonce 96-bit cho từng bản ghi thứ seq được tính bằng phép XOR giữa vector khởi tạo tĩnh iv (12 byte) và số thứ tự bản ghi seq (64-bit mở rộng trái bằng các byte 0). Nhờ cấu trúc này:",
    )
    add_bullet(
        doc,
        "Chống nghe lén tuyệt đối: ",
        "Mỗi bản ghi có một Nonce duy nhất tăng dần theo số thứ tự seq, nên ngay cả khi Client gửi cùng một bộ trọng số hoặc cùng một chuỗi đánh dấu CLIENT_0_SECRET_METRICS_DEMO ở hai vòng liên tiếp, bản mã sinh ra trên đường truyền vẫn khác biệt hoàn toàn (tính chất IND-CPA).",
    )
    add_bullet(
        doc,
        "Chống sửa đổi và phát lại gói tin (Anti-Tampering & Anti-Replay): ",
        "Chỉ cần kẻ tấn công lật 1 bit duy nhất trong bản mã C, trong thẻ Poly1305 16 byte, hoặc trong 5 byte tiêu đề độ dài AAD, hay cố tình chèn lặp lại một gói tin cũ (sai số thứ tự seq), hàm AEAD_Dec lập tức trả về lỗi giải mã và ngắt kết nối bằng cảnh báo fatal bad_record_mac.",
    )
    add_bullet(
        doc,
        "Hiệu năng tối ưu trên mọi kiến trúc phần cứng: ",
        "ChaCha20-Poly1305 đạt tốc độ hàng gigabit/giây ngay cả trên các thiết bị biên IoT/ARM không có tập lệnh tăng tốc phần cứng AES-NI, đồng thời miễn nhiễm trước tấn công kênh kề cache-timing vốn hay gặp ở cài đặt AES bằng phần mềm.",
    )

    add_heading(doc, "1.4. Hàm băm SHA-256 và Lịch trình dẫn xuất khóa HKDF trong TLS 1.3", level=3)
    add_body_p(
        doc,
        "Hàm băm mật mã SHA-256 (thuộc họ SHA-2, chuẩn FIPS 180-4) ánh xạ thông điệp độ dài tùy ý thành chuỗi tóm tắt cố định 256 bit (32 byte) thỏa mãn ba tính chất: kháng tiền ảnh (preimage resistance), kháng tiền ảnh bậc hai và kháng đụng độ (collision resistance, độ phức tạp tấn công sinh nhật 2^{128}). Trong hệ thống Flower-TLS, SHA-256 đóng ba vai trò then chốt: (1) băm nội dung TBS (To-Be-Signed) của chứng chỉ X.509v3 trước khi CA ký; (2) tính Transcript-Hash tích lũy toàn bộ các thông điệp bắt tay để chống tấn công hạ cấp giao thức; và (3) làm hàm băm nền cho cơ chế HKDF (RFC 5869).",
        parse_sub_sup=True,
    )
    add_body_p(
        doc,
        "HKDF gồm hai bước tách biệt là HKDF-Extract(salt, IKM) để cô đặc độ hỗn loạn (entropy) từ bí mật đầu vào IKM thành khóa giả ngẫu nhiên PRK, và HKDF-Expand-Label(Secret, Label, Context, Length) để mở rộng thành các khóa độc lập cho từng chiều truyền (client/server) và từng giai đoạn (handshake/application). Lịch trình dẫn xuất khóa (Key Schedule) của TLS 1.3 phân tách rành mạch ba tầng bí mật: Early Secret (dùng cho 0-RTT nếu bật), Handshake Secret (dẫn xuất từ bí mật chung X25519 để mã hóa ngay Certificate, CertificateVerify và Finished), và Master Secret (dẫn xuất cặp khóa client_application_traffic_secret_0 và server_application_traffic_secret_0 cho luồng gRPC). Việc tách biệt khóa theo từng chiều truyền và từng ngữ cảnh bằng nhãn chữ nhật ký (Transcript-Hash) đảm bảo tính độc lập mật mã (Key Separation) và ngăn chặn tấn công phản chiếu (Reflection Attack).",
    )

    # -------------------------------------------------------------------------
    # 2. Hạ tầng khóa công khai PKI và X.509v3
    # -------------------------------------------------------------------------
    add_heading(doc, "2. Hạ tầng khóa công khai (PKI) và Chứng chỉ số X.509v3 (RFC 5280)", level=2)

    add_heading(doc, "2.1. Bài toán xác thực khóa công khai, Chuỗi tin cậy và liên kết SKI/AKI", level=3)
    add_body_p(
        doc,
        "Thuật toán trao đổi khóa X25519 tự nó chỉ ngăn được kẻ nghe lén thụ động chứ không ngăn được kẻ tấn công MITM chủ động mạo danh đứng giữa thiết lập hai phiên X25519 riêng biệt với Client và Server. Để giải quyết triệt để vấn đề “làm sao Client biết chắc khóa công khai nhận được thực sự thuộc về Flower Server hợp pháp?”, an toàn thông tin hiện đại sử dụng Hạ tầng khóa công khai (PKI – Public Key Infrastructure). Thành phần hạt nhân của PKI là Tổ chức chứng thực số (CA – Certificate Authority) đóng vai trò bên thứ ba tin cậy (Trust Anchor): CA sử dụng khóa bí mật của mình để ký xác nhận sự ràng buộc giữa danh tính (Subject + SAN) và khóa công khai của máy chủ, tạo thành Chứng chỉ số X.509v3.",
    )
    add_body_p(
        doc,
        "Khi Client kết nối tới Flower Server, Client không cần tin tưởng trực tiếp chứng chỉ Server ngay từ đầu mà chỉ cần sở hữu trước bản sao công khai của chứng chỉ Root CA (certs/ca.crt) được cài đặt ngoài băng (out-of-band). Quá trình xác minh chuỗi tin cậy (Chain of Trust) nối từ chứng chỉ lá (Leaf/End-Entity, depth=0) ngược lên Root CA (depth=1) thông qua hai mã định danh khóa quan trọng chuẩn RFC 5280 là SKI (Subject Key Identifier — hàm băm SHA-1 của khóa công khai chủ thể) và AKI (Authority Key Identifier — trỏ chính xác về SKI của CA đã ký chứng chỉ đó). Hình 1 minh họa cấu trúc chuỗi tin cậy hai tầng và khớp nối giá trị SKI/AKI trích xuất trực tiếp từ hạ tầng PKI thực tế của đồ án.",
    )
    add_figure(
        doc,
        fig_dir / "fig7_pki_chain_detail.png",
        "Hình 1. Mô hình chuỗi tin cậy PKI (X.509v3) và liên kết định danh khóa SKI/AKI trích xuất từ OpenSSL 3.2.1.",
        width_inches=6.05,
    )
    add_body_p(
        doc,
        "Quan sát Hình 1 có thể thấy tính toàn vẹn toán học của chuỗi tin cậy được liên kết chặt chẽ đến từng byte: giá trị Subject Key Identifier của Root CA (8D:3E:71:D7:AF:19:27:6A:...) trùng khớp 100% với trường Authority Key Identifier ghi trong chứng chỉ Flower Server (server.crt). Đồng thời, cơ chế thẩm định 5 lớp ở phía Client được thực thi nối tiếp nhau: chỉ khi tất cả 5 lớp (khớp AKI→SKI, chữ ký RSA-SHA256 hợp lệ, còn hiệu lực thời gian, đúng quyền CA:FALSE & EKU=serverAuth, và trùng khớp SAN với địa chỉ đích) đều trả về thành công thì kênh gRPC mới được phép mở; bất kỳ vi phạm nào đều kích hoạt cơ chế từ chối ngay tại tầng TLS (Fail-Closed).",
    )

    add_heading(doc, "2.2. Cấu trúc X.509v3 và 6 phần mở rộng bắt buộc trong gRPC/TLS hiện đại", level=3)
    add_body_p(
        doc,
        "Chứng chỉ X.509v3 được mã hóa nhị phân theo quy tắc ASN.1 DER (Distinguished Encoding Rules) và thường lưu trữ ở dạng văn bản Base64 bọc giữa thẻ BEGIN/END CERTIFICATE gọi là định dạng PEM. Một chứng chỉ gồm ba phần lớn: tbsCertificate (chứa Version=v3, Serial Number duy nhất, thuật toán ký, Issuer DN, Validity NotBefore/NotAfter, Subject DN, SubjectPublicKeyInfo và danh sách Extensions), signatureAlgorithm và signatureValue. Trong thực tế triển khai Flower/gRPC (sử dụng thư viện BoringSSL bên dưới), việc chỉ điền đúng tên miền vào trường Common Name (CN) theo chuẩn X.509v1 cũ đã bị loại bỏ hoàn toàn từ RFC 2818 và chuẩn CA/Browser Forum. Bảng 7 hệ thống hóa đặc tả của 6 phần mở rộng X.509v3 cốt lõi và hành vi kiểm tra tương ứng của gRPC/BoringSSL.",
    )
    add_styled_table(
        doc,
        headers=["Phần mở rộng (Extension)", "Cờ Critical", "Giá trị thiết lập trong đồ án", "Vai trò bảo mật & Hành vi của gRPC/BoringSSL"],
        rows=[
            [
                "Basic Constraints (OID 2.5.29.19)",
                "critical",
                "Root CA: CA:TRUE, pathlen:0\nServer: CA:FALSE",
                "Phân tách rành mạch quyền ký chứng chỉ. Đặt CA:FALSE trên Server chặn lỗ hổng một Server bị xâm nhập tự ký chứng chỉ giả mạo cho tên miền khác; pathlen:0 ngăn Root CA sinh thêm Intermediate CA trái phép.",
            ],
            [
                "Key Usage (OID 2.5.29.15)",
                "critical",
                "Root CA: keyCertSign, cRLSign\nServer: digitalSignature, keyEncipherment",
                "Giới hạn thao tác mật mã được phép của cặp khóa. Khóa Server phải có cờ digitalSignature để ký thông điệp CertificateVerify trong bắt tay TLS 1.3.",
            ],
            [
                "Extended Key Usage (OID 2.5.29.37)",
                "non-critical",
                "Server: serverAuth (TLS Web Server Authentication)",
                "Chỉ định ngữ cảnh ứng dụng hợp lệ. Ngăn chặn việc lạm dụng chứng chỉ ký email hoặc chứng chỉ clientAuth để đóng giả làm máy chủ TLS.",
            ],
            [
                "Subject Alternative Name – SAN (OID 2.5.29.17)",
                "non-critical",
                "DNS:localhost,\nIP Address:127.0.0.1",
                "BẮT BUỘC đối với gRPC/BoringSSL. Client đối chiếu địa chỉ đích (IP hoặc hostname) trực tiếp với danh sách SAN và bỏ qua hoàn toàn trường CN. Nếu thiếu hoặc sai SAN, gRPC ngắt kết nối với lỗi Hostname Verification Check failed.",
            ],
            [
                "Subject Key Identifier – SKI (OID 2.5.29.14)",
                "non-critical",
                "Hash SHA-1 (160-bit) của khóa công khai chủ thể",
                "Định danh duy nhất khóa công khai của chứng chỉ, giúp bộ xây dựng chuỗi chứng chỉ (Path Builder) phân biệt nhanh các chứng chỉ khi CA thực hiện xoay vòng khóa (Key Rollover).",
            ],
            [
                "Authority Key Identifier – AKI (OID 2.5.29.35)",
                "non-critical",
                "keyid:8D:3E:71:D7:... (trỏ tới SKI của Root CA)",
                "Ràng buộc mật mã chứng chỉ lá với đúng khóa ký của CA phát hành, hỗ trợ xác minh nhanh chuỗi tin cậy theo chuẩn RFC 5280.",
            ],
        ],
        caption="Bảng 7. Đặc tả các phần mở rộng (Extensions) X.509v3 và hành vi kiểm tra của gRPC/BoringSSL.",
        col_widths=[3.2, 1.8, 4.1, 6.9],
        font_pt=9.5,
    )
    add_callout_box(
        doc,
        "Lưu ý kỹ thuật thực tiễn về lệnh openssl x509",
        "Một sai lầm rất phổ biến khi sinh chứng chỉ tự ký bằng OpenSSL là quên truyền tham số -extfile <file.ext> tại bước ký CSR (openssl x509 -req). Mặc định, OpenSSL không sao chép các phần mở rộng từ tệp CSR sang chứng chỉ đầu ra nhằm tránh rủi ro người xin cấp tự ý chèn CA:TRUE. Nếu thiếu -extfile, chứng chỉ tạo ra sẽ rơi về phiên bản X.509v1 không có SAN và lập tức bị gRPC từ chối.",
    )

    add_heading(doc, "2.3. Vòng đời quản lý chứng chỉ và cơ chế thu hồi (CRL / OCSP)", level=3)
    add_body_p(
        doc,
        "Một hạ tầng PKI an toàn không chỉ dừng ở bước phát hành chứng chỉ ban đầu mà phải kiểm soát trọn vẹn vòng đời gồm năm giai đoạn: (1) Sinh khóa bí mật (Key Generation) trong môi trường bảo vệ và gán quyền truy cập tối thiểu (chỉ đọc bởi tiến trình máy chủ); (2) Khởi tạo yêu cầu ký CSR và thẩm định danh tính (Enrollment & Verification); (3) Ký phát hành và phân phối chứng chỉ công khai (Issuance & Distribution); (4) Luân chuyển gia hạn định kỳ trước thời điểm hết hạn NotAfter (Renewal/Rotation — khuyến nghị 90–365 ngày cho chứng chỉ lá để giảm cửa sổ rủi ro nếu rò rỉ khóa); và (5) Thu hồi khẩn cấp (Revocation) ngay khi phát hiện nghi vấn lộ khóa bí mật.",
    )
    add_body_p(
        doc,
        "Trong môi trường sản xuất quy mô lớn, hai cơ chế tiêu chuẩn được sử dụng để thông báo chứng chỉ đã bị thu hồi trước hạn là CRL (Certificate Revocation List — danh sách số sê-ri bị thu hồi do CA định kỳ ký phát hành) và OCSP (Online Certificate Status Protocol — truy vấn trạng thái thời gian thực theo từng số sê-ri, thường kết hợp OCSP Stapling để Server đính kèm bằng chứng trạng thái ngay trong bắt tay TLS nhằm tránh lộ quyền riêng tư của Client và giảm độ trễ). Trong phạm vi phòng thí nghiệm khép kín của đồ án IE105, Root CA nội bộ có cờ cRLSign sẵn sàng để tích hợp phân phối CRL nội bộ khi mở rộng triển khai thực tế trên mạng WAN.",
    )

    # -------------------------------------------------------------------------
    # 3. Giao thức TLS 1.3 (RFC 8446) và gRPC/OpenSSL
    # -------------------------------------------------------------------------
    add_heading(doc, "3. Giao thức TLS 1.3 (RFC 8446) và cơ chế triển khai trong gRPC/OpenSSL", level=2)

    add_heading(doc, "3.1. Bước tiến kiến trúc từ TLS 1.2 lên TLS 1.3", level=3)
    add_body_p(
        doc,
        "Được tổ chức IETF phê chuẩn chính thức vào tháng 8/2018 (RFC 8446) sau gần một thập kỷ nghiên cứu và phân tích hình thức, TLS 1.3 đại diện cho cuộc cải tổ toàn diện nhất trong lịch sử giao thức bảo mật tầng vận chuyển. Khác với các bản cập nhật trước vốn giữ lại nhiều thuật toán cũ để tương thích ngược — tạo điều kiện cho hàng loạt tấn công hạ cấp (Downgrade Attacks như FREAK, Logjam, DROWN) — TLS 1.3 cắt bỏ dứt khoát mọi thành phần mật mã yếu và tối giản số lượng bộ mã hóa (Cipher Suites) xuống chỉ còn 5 bộ thuần AEAD (trong đó phổ biến nhất là TLS_AES_256_GCM_SHA384, TLS_CHACHA20_POLY1305_SHA256 và TLS_AES_128_GCM_SHA256). Bảng 8 đối chiếu chi tiết những khác biệt cốt lõi giữa TLS 1.2 và TLS 1.3.",
    )
    add_styled_table(
        doc,
        headers=["Tiêu chí so sánh", "TLS 1.2 (RFC 5246)", "TLS 1.3 (RFC 8446) – Dùng trong đồ án"],
        rows=[
            [
                "Độ trễ bắt tay đầy đủ",
                "2-RTT (cần 2 vòng khứ hồi trước khi gửi dữ liệu ứng dụng đầu tiên).",
                "1-RTT (giảm 50% độ trễ thiết lập kênh nhờ gửi sẵn khóa chia sẻ key_share trong ClientHello).",
            ],
            [
                "Tính bí mật về phía trước (PFS)",
                "Tùy chọn (vẫn cho phép RSA Key Transport tĩnh không có PFS).",
                "Bắt buộc 100% (chỉ dùng ECDHE/FFDHE tạm thời; loại bỏ hoàn toàn trao đổi khóa tĩnh).",
            ],
            [
                "Thuật toán mã hóa dữ liệu",
                "Hỗ trợ nhiều chế độ yếu (RC4, 3DES, AES-CBC dễ dính BEAST/Lucky13/POODLE).",
                "Chỉ cho phép AEAD (AES-GCM, ChaCha20-Poly1305, AES-CCM); loại bỏ hoàn toàn CBC và MAC-then-Encrypt.",
            ],
            [
                "Mã hóa thông điệp bắt tay",
                "Chứng chỉ Server (Certificate) truyền ở dạng văn bản rõ (plaintext) — kẻ nghe lén biết danh tính CN/SAN.",
                "Toàn bộ các thông điệp sau ServerHello (EncryptedExtensions, Certificate, CertificateVerify, Finished) đều được mã hóa.",
            ],
            [
                "Nén dữ liệu & Tái đàm phán",
                "Cho phép TLS Compression (lỗ hổng CRIME) và Renegotiation (nguy cơ tiêm phiên).",
                "Cấm hoàn toàn TLS Compression và Renegotiation; thay bằng cơ chế KeyUpdate an toàn.",
            ],
            [
                "Chữ ký số bắt tay",
                "Cho phép MD5/SHA-1 và PKCS#1 v1.5 trong nhiều ngữ cảnh cũ.",
                "Loại bỏ MD5/SHA-1; bắt buộc RSA-PSS hoặc ECDSA/EdDSA cho thông điệp CertificateVerify.",
            ],
            [
                "Chống tấn công hạ cấp",
                "Phụ thuộc phần mở rộng SCSV bổ sung về sau.",
                "Tích hợp giá trị sentinel đặc biệt vào 8 byte cuối ServerHello.random theo chuẩn RFC 8446 mục 4.1.3.",
            ],
        ],
        caption="Bảng 8. So sánh chi tiết kiến trúc và tính năng mật mã giữa TLS 1.2 và TLS 1.3 (RFC 8446).",
        col_widths=[3.4, 6.0, 6.6],
        font_pt=9.5,
    )

    add_heading(doc, "3.2. Tầng Bản ghi (Record Layer) và Luồng bắt tay 1-RTT chi tiết", level=3)
    add_body_p(
        doc,
        "Mọi thông điệp TLS đều được đóng gói qua Tầng Bản ghi (Record Layer) nằm trực tiếp trên luồng byte TCP trước khi đi xuống tầng mạng. Trong TLS 1.3, để tương thích với các thiết bị mạng trung gian cũ (middleboxes như tường lửa doanh nghiệp hoặc bộ cân bằng tải vốn hay ngắt kết nối nếu thấy mã phiên bản lạ 0x0304 ở tiêu đề ngoài), RFC 8446 quy định mọi bản ghi đã mã hóa đều mang tiêu đề ngoài dài đúng 5 byte gồm: ContentType = 0x17 (Application Data, dù bên trong có thể chứa thông điệp Handshake hay Alert), LegacyRecordVersion = 0x0303 (tương ứng mã phiên bản TLS 1.2), và trường độ dài Length (2 byte Big-Endian, tối đa 16.384 + 256 byte).",
    )
    add_body_p(
        doc,
        "Phần tải bên trong bản ghi (TLSInnerPlaintext) bao gồm dữ liệu thực (payload gRPC/HTTP2), nối thêm 1 byte loại nội dung thực (0x16 cho Handshake, 0x17 cho Application Data, 0x15 cho Alert) và các byte đệm tùy chọn; toàn bộ khối này được mã hóa AEAD kèm 16 byte thẻ xác thực Poly1305/GCM ở cuối. Đặc điểm nhận dạng tiêu đề 5 byte 17 03 03 <len_hi> <len_lo> này là cơ sở kỹ thuật cực kỳ quan trọng mà Nhóm 10 sẽ sử dụng trực tiếp để giải phẫu từng byte gói tin #98 bắt được trên Wireshark 5.0.0 tại Chương IV.",
    )
    add_body_p(
        doc,
        "Luồng bắt tay 1-RTT diễn ra tuần tự trong một vòng khứ hồi duy nhất: (1) Client gửi ClientHello chứa số ngẫu nhiên 32 byte, danh sách bộ mã hóa, phần mở rộng supported_versions (0x0304), signature_algorithms, ALPN (h2 cho gRPC), SNI (server_name nếu kết nối bằng tên miền) và khóa công khai tạm thời key_share (X25519); (2) Server phản hồi trong cùng một đợt truyền gồm ServerHello (chọn TLS_CHACHA20_POLY1305_SHA256 và gửi khóa công khai tạm thời B = b·G), ngay sau đó cả hai phía dẫn xuất Handshake Secret để Server mã hóa luôn cụm {EncryptedExtensions, Certificate, CertificateVerify (ký bằng RSA-PSS trên Transcript-Hash), Finished (HMAC chứng minh toàn vẹn bắt tay)}; (3) Client giải mã cụm thông điệp này, thực thi chuỗi thẩm định 5 lớp lên chứng chỉ X.509v3, kiểm tra chữ ký RSA-PSS và thẻ Finished; nếu mọi điều kiện đều hợp lệ, Client gửi thông điệp {Finished} đã mã hóa và lập tức chuyển sang trạng thái truyền dữ liệu ứng dụng gRPC (HTTP/2 frames) được mã hóa bằng Application Traffic Secret.",
    )

    add_heading(doc, "3.3. Cách gRPC/BoringSSL và Flower tích hợp TLS 1.3 với OpenSSL", level=3)
    add_body_p(
        doc,
        "Một điểm kiến trúc quan trọng cần làm rõ khi kết hợp OpenSSL và Flower là vai trò phân công giữa hai thành phần: bộ công cụ OpenSSL 3.2.1 đóng vai trò cung cấp hạ tầng PKI (tạo cặp khóa RSA, cấu hình X.509v3, ký chứng chỉ, kiểm tra chuỗi openssl verify và kiểm thử bắt tay trực tiếp openssl s_client), trong khi tầng truyền tải thời gian thực của Flower (gói Python grpcio) sử dụng nhân mật mã BoringSSL (nhánh mã nguồn mở của OpenSSL do Google duy trì, tương thích 100% chuẩn PEM/X.509v3 và RFC 8446). Nhờ chuẩn hóa hoàn toàn trên định dạng PEM và chuẩn TLS 1.3, mọi chứng chỉ sinh từ OpenSSL 3.2.1 đều tương thích liền mạch với nhân TLS của gRPC.",
    )
    add_body_p(
        doc,
        "Tại tầng API của Flower (phiên bản 1.46.0): ở phía Server, khi gọi fl.server.start_server(..., certificates=(ca_bytes, cert_bytes, key_bytes)), Flower khởi tạo đối tượng grpc.ssl_server_credentials([(key_bytes, cert_bytes)], root_certificates=ca_bytes, require_client_auth=False) và gắn lên cổng gRPC thông qua server.add_secure_port() thay vì add_insecure_port(). Ở phía Client, khi gọi fl.client.start_client(..., root_certificates=ca_bytes, insecure=False), Flower khởi tạo grpc.ssl_channel_credentials(root_certificates=ca_bytes) và mở kênh grpc.secure_channel() có bật mặc định kiểm tra chữ ký CA, thời hạn chứng chỉ, EKU và đối chiếu SAN/Hostname. Trong chế độ Server-side TLS (một chiều), Server buộc phải chứng minh danh tính bằng chứng chỉ hợp lệ với mọi Client, còn Client xác thực được Server và bảo mật toàn bộ kênh truyền hai chiều mà không phải gánh chi phí quản trị cấp phát chứng chỉ riêng lẻ cho hàng nghìn thiết bị biên.",
    )
