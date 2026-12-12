"""Chapter V: Conclusion & Roadmap, IEEE References, and Technical Appendices A, B, C."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt
from .doc_helpers import (
    FONT_VN,
    add_body_p,
    add_bullet,
    add_code_block,
    add_figure,
    add_heading,
)

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def _clean_log(text: str) -> str:
    return ANSI_RE.sub("", text).replace("\r\n", "\n").strip()


def _find_openssl() -> str:
    for cand in (
        r"C:\Program Files\Git\usr\bin\openssl.exe",
        r"C:\Program Files\OpenSSL-Win64\bin\openssl.exe",
        "openssl",
    ):
        if cand == "openssl" or Path(cand).is_file():
            return cand
    return "openssl"


def _cert_summary_text(cert_path: Path) -> str:
    """Extract clean, authentic OpenSSL X.509v3 fields (excluding raw multi-line RSA modulus hex)."""
    openssl = _find_openssl()
    cmd = [
        openssl,
        "x509",
        "-in",
        str(cert_path),
        "-noout",
        "-text",
        "-certopt",
        "no_pubkey,no_sigdump",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode == 0 and res.stdout.strip():
        return res.stdout.strip()
    return f"[Could not extract {cert_path.name}: {res.stderr.strip()}]"


def append_chapter5_and_appendices(doc: docx.Document, fig_dir: Path, project_root: Path) -> None:
    # =========================================================================
    # CHƯƠNG V. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN
    # =========================================================================
    add_heading(doc, "Chương V. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", level=1, page_break_before=True)

    add_heading(doc, "1. Tổng kết các kết quả đạt được", level=2)
    add_body_p(
        doc,
        "Qua quá trình nghiên cứu lý thuyết, phân tích mô hình mối đe dọa, thiết kế kiến trúc, lập trình triển khai và kiểm chứng thực nghiệm nghiêm ngặt, Nhóm 10 đã hoàn thành trọn vẹn 100% mục tiêu đề ra cho đề tài “Triển khai giao tiếp an toàn trong Flower (Federated Learning) bằng OpenSSL” trong khuôn khổ học phần Nhập môn bảo đảm An Toàn Thông Tin (IE105). Bốn đóng góp cốt lõi của đồ án bao gồm:",
    )
    add_bullet(
        doc,
        "Về cơ sở lý thuyết và mô hình mối đe dọa: ",
        "Hệ thống hóa đầy đủ mô hình kẻ tấn công Dolev-Yao và ma trận mối đe dọa STRIDE đặc thù cho giao thức gRPC/HTTP2 trong Học liên kết, đồng thời phân tích sâu 4 trụ cột mật mã học trong TLS 1.3 (RSA-PSS, X25519/PFS, AEAD ChaCha20-Poly1305, SHA-256/HKDF) và chuẩn chứng chỉ X.509v3 (RFC 5280).",
    )
    add_bullet(
        doc,
        "Về xây dựng Hạ tầng khóa công khai (PKI): ",
        "Tự động hóa hoàn toàn quy trình sinh và xác minh 4 bộ chứng chỉ X.509v3 bằng OpenSSL 3.2.1 (Root CA RSA 4096-bit với CA:TRUE, pathlen:0; Server RSA 2048-bit với CA:FALSE, EKU=serverAuth và SAN=localhost/127.0.0.1; cùng Fake CA và Bad-SAN cho kiểm thử âm tính), đi kèm quy trình vệ sinh bảo mật chặn triệt để rò rỉ khóa bí mật (*.key) trên GitHub và gói nộp bài.",
    )
    add_bullet(
        doc,
        "Về triển khai phần mềm Học liên kết an toàn: ",
        "Xây dựng ứng dụng Flower Server/Client mô-đun hóa trên tập dữ liệu Iris (phân hoạch StratifiedKFold) hỗ trợ bật/tắt TLS linh hoạt qua dòng lệnh, bảo toàn 100% chất lượng hội tụ của thuật toán FedAvg (93.33% Accuracy, 0.2239 Log Loss).",
    )
    add_bullet(
        doc,
        "Về bằng chứng thực nghiệm đa chiều: ",
        "Thực thi thành công 7/7 kịch bản kiểm thử gồm bắt tay TLS 1.3 hợp lệ (Verify return code: 0), chặn đứng 4/4 kịch bản tấn công/sai cấu hình (Fake CA, OS Store, Bad SAN, Downgrade Plaintext), giải phẫu từng byte gói tin Wireshark/TShark 5.0.0 chứng minh xóa sạch 6/6 gói lộ văn bản rõ và thống kê định lượng băng thông (TShark io,phs) cùng thời gian thực thi (overhead không đáng kể, nằm gọn trong biên độ nhiễu hệ thống).",
    )

    add_heading(doc, "2. Các kinh nghiệm kỹ thuật thực tiễn đúc kết", level=2)
    add_body_p(
        doc,
        "Bên cạnh các kết quả định lượng, quá trình triển khai trực tiếp trên OpenSSL 3.2.1, Flower 1.46.0, gRPC/BoringSSL và Wireshark 5.0.0 mang lại năm bài học kỹ thuật có giá trị ứng dụng cao cho các dự án bảo mật hệ thống phân tán trong tương lai:",
    )
    add_bullet(
        doc,
        "Bắt buộc sử dụng phần mở rộng SAN qua -extfile khi ký chứng chỉ gRPC: ",
        "Nhân BoringSSL trong gRPC bỏ qua hoàn toàn trường Common Name (CN) cũ; nếu quên truyền -extfile chứa subjectAltName (cả DNS và IP) tại lệnh openssl x509 -req, mọi kết nối hợp lệ đều sẽ bị từ chối với lỗi Hostname Verification Check failed.",
    )
    add_bullet(
        doc,
        "Phân tách rành mạch khóa bí mật và tự động hóa hậu kiểm đóng gói: ",
        "Thiết kế quy tắc .gitignore kết hợp kiểm toán tự động trong script đóng gói giúp loại trừ vĩnh viễn nguy cơ đẩy nhầm tệp server.key hay ca.key lên kho lưu trữ công khai.",
    )
    add_bullet(
        doc,
        "Kiểm thử âm tính (Negative Testing) quan trọng ngang hàng kiểm thử dương tính: ",
        "Chỉ thấy Client kết nối thành công là chưa đủ chứng minh bảo mật; bốn kịch bản Test 2a–2d mới thực sự khẳng định hệ thống không mắc lỗi tắt nhầm xác minh chứng chỉ (disable certificate verification) vốn rất hay xảy ra trong thực tế.",
    )
    add_bullet(
        doc,
        "Phân hoạch StratifiedKFold cho dữ liệu Học liên kết nhiều lớp: ",
        "Đảm bảo mọi Client đều sở hữu đủ 3 lớp nhãn của tập Iris giúp tránh lỗi lệch kích thước ma trận trọng số coef_ khi tổng hợp FedAvg với mô hình LogisticRegression.",
    )
    add_bullet(
        doc,
        "Phương pháp dùng chuỗi đánh dấu (Leakage Canary) kết hợp giải phẫu byte IEEE-754: ",
        "Giúp biến việc kiểm chứng tính bí mật trên Wireshark từ nhận xét cảm tính thành bằng chứng khoa học định lượng sắc nét (6 gói lộ rõ so với 0 gói dưới TLS 1.3).",
    )

    add_heading(doc, "3. Hạn chế hiện tại và Lộ trình phát triển Phòng thủ theo chiều sâu", level=2)
    add_body_p(
        doc,
        "Như đã phân định minh bạch tại Chương I (Bảng 3), triển khai Server-side TLS 1.3 trong đồ án giải quyết triệt để các mối đe dọa trên kênh truyền mạng, nhưng chưa bao phủ bài toán xác thực danh tính từng Client, tấn công từ một Server trung thực nhưng tò mò (Honest-but-Curious Server) hay các Client độc hại đầu độc mô hình. Để tiến tới một nền tảng Học liên kết sẵn sàng cho môi trường sản xuất (Production-Grade FL) trong y tế hoặc tài chính, Nhóm 10 đề xuất lộ trình nâng cấp 4 giai đoạn theo triết lý Phòng thủ theo chiều sâu (Defense-in-Depth) minh họa ở Hình 9:",
    )
    add_figure(
        doc,
        fig_dir / "fig9_security_roadmap.png",
        "Hình 9. Lộ trình nâng cấp kiến trúc bảo mật phòng thủ theo chiều sâu (Defense-in-Depth) cho Flower.",
        width_inches=5.75,
    )
    add_bullet(
        doc,
        "Giai đoạn 2 — Xác thực hai chiều (mTLS) & Di chuyển lên kiến trúc SuperLink/SuperNode: ",
        "Cấp phát chứng chỉ lá riêng (EKU=clientAuth) cho từng Client/SuperNode hoặc tích hợp xác thực khóa công khai ECDSA tích hợp sẵn của Flower SuperLink (--auth-list-public-keys), đồng thời bổ sung phân phối danh sách thu hồi chứng chỉ (CRL/OCSP) và xoay vòng chứng chỉ tự động qua giao thức ACME/Vault PKI.",
    )
    add_bullet(
        doc,
        "Giai đoạn 3 — Bảo vệ quyền riêng tư tầng mô hình (Differential Privacy & Secure Aggregation): ",
        "Tích hợp các cơ chế DP-FedAvg (cắt ngưỡng chuẩn L2 và thêm nhiễu Gaussian trên từng Client) cùng giao thức tổng hợp an toàn mật mã SecAgg/SecAgg+ có sẵn trong hệ sinh thái Flower để ngay cả Flower Server cũng không thể suy ngược dữ liệu gốc từ trọng số riêng lẻ của từng bệnh viện/ngân hàng.",
    )
    add_bullet(
        doc,
        "Giai đoạn 4 — Chống đầu độc mô hình (Byzantine-Robust Aggregation) & Mật mã hậu lượng tử (PQC): ",
        "Thay thế FedAvg thuần túy bằng các thuật toán tổng hợp kháng lỗi Byzantine như Krum, Trimmed Mean hoặc Coordinate-wise Median để lọc bỏ cập nhật độc hại; đồng thời theo dõi lộ trình tích hợp trao đổi khóa lai hậu lượng tử (như X25519MLKEM768 trên OpenSSL 3.5+) nhằm phòng ngừa sớm kịch bản tấn công “Thu thập hôm nay, giải mã tương lai” (Harvest Now, Decrypt Later).",
    )

    # =========================================================================
    # NGUỒN THAM KHẢO (12 IEEE Citations)
    # =========================================================================
    add_heading(doc, "NGUỒN THAM KHẢO", level=1, page_break_before=True)
    references = [
        '[1] H. B. McMahan, E. Moore, D. Ramage, S. Hampson, and B. A. y Arcas, "Communication-Efficient Learning of Deep Networks from Decentralized Data," in Proceedings of the 20th International Conference on Artificial Intelligence and Statistics (AISTATS), vol. 54, pp. 1273–1282, 2017.',
        '[2] D. J. Beutel et al., "Flower: A Friendly Federated Learning Research Framework," arXiv preprint arXiv:2007.14390, 2020. [Online]. Available: https://flower.ai/docs/framework/',
        '[3] E. Rescorla, "The Transport Layer Security (TLS) Protocol Version 1.3," IETF RFC 8446, Aug. 2018. [Online]. Available: https://datatracker.ietf.org/doc/html/rfc8446',
        '[4] D. Cooper et al., "Internet X.509 Public Key Infrastructure Certificate and Certificate Revocation List (CRL) Profile," IETF RFC 5280, May 2008. [Online]. Available: https://datatracker.ietf.org/doc/html/rfc5280',
        '[5] Y. Nir and A. Langley, "ChaCha20 and Poly1305 for IETF Protocols," IETF RFC 8439, Jun. 2018. [Online]. Available: https://datatracker.ietf.org/doc/html/rfc8439',
        '[6] A. Langley, M. Hamburg, and S. Turner, "Elliptic Curves for Security (X25519/X448)," IETF RFC 7748, Jan. 2016. [Online]. Available: https://datatracker.ietf.org/doc/html/rfc7748',
        '[7] H. Krawczyk and P. Eronen, "HMAC-based Extract-and-Expand Key Derivation Function (HKDF)," IETF RFC 5869, May 2010.',
        '[8] K. Moriarty, B. Kaliski, J. Jonsson, and A. Rusch, "PKCS #1: RSA Cryptography Specifications Version 2.2 (RSASSA-PSS)," IETF RFC 8017, Nov. 2016.',
        '[9] OpenSSL Software Foundation, "OpenSSL 3.2 Documentation — x509, req, verify, and s_client," 2024. [Online]. Available: https://docs.openssl.org/3.2/',
        '[10] gRPC Authors, "gRPC Authentication and TLS Security Guide," Cloud Native Computing Foundation (CNCF). [Online]. Available: https://grpc.io/docs/guides/auth/',
        '[11] L. Zhu, Z. Liu, and S. Han, "Deep Leakage from Gradients," in Advances in Neural Information Processing Systems (NeurIPS), vol. 32, 2019.',
        '[12] E. Barker, "Recommendation for Key Management — Part 1: General (Revision 5)," NIST Special Publication 800-57 Part 1 Rev. 5, May 2020.',
    ]
    for ref in references:
        p = doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4.5)
        p.paragraph_format.line_spacing = 1.18
        p.paragraph_format.left_indent = Cm(0.9)
        p.paragraph_format.first_line_indent = Cm(-0.9)
        r = p.add_run(ref)
        r.font.name = FONT_VN
        r.font.size = Pt(11.0)

    # =========================================================================
    # PHỤ LỤC A — CẤU TRÚC CHỨNG CHỈ X.509v3 THỰC TẾ
    # =========================================================================
    add_heading(doc, "PHỤ LỤC A. TRÍCH XUẤT CHI TIẾT CHỨNG CHỈ X.509v3 THỰC TẾ", level=1, page_break_before=True)
    add_body_p(
        doc,
        "Phụ lục này trích xuất nguyên văn các trường siêu dữ liệu và phần mở rộng X.509v3 (ẩn khối hex khóa công khai và chữ ký thô bằng tùy chọn -certopt no_pubkey,no_sigdump để bảo đảm dễ đọc) từ 4 chứng chỉ công khai sinh bằng OpenSSL 3.2.1 trong thư mục certs/ của đồ án.",
    )
    certs_dir = project_root / "certs"
    for fname, title in (
        ("ca.crt", "A.1. Chứng chỉ Root CA chính thức (certs/ca.crt — RSA 4096-bit, pathlen:0)"),
        ("server.crt", "A.2. Chứng chỉ Flower Server hợp lệ (certs/server.crt — SAN: localhost, 127.0.0.1)"),
        ("server_bad_san.crt", "A.3. Chứng chỉ Sai tên miền phục vụ Test 2c (certs/server_bad_san.crt)"),
        ("fake_ca.crt", "A.4. Chứng chỉ Root CA giả mạo phục vụ Test 2a (certs/fake_ca.crt)"),
    ):
        add_code_block(doc, _cert_summary_text(certs_dir / fname), title=title, font_pt=7.6)

    # =========================================================================
    # PHỤ LỤC B — NHẬT KÝ KIỂM THỬ THỰC NGHIỆM GỐC
    # =========================================================================
    add_heading(doc, "PHỤ LỤC B. NHẬT KÝ KIỂM THỬ THỰC NGHIỆM GỐC (EVIDENCE LOGS)", level=1, page_break_before=True)
    add_body_p(
        doc,
        "Phụ lục này lưu giữ các bản ghi nhật ký gốc được trích trực tiếp từ thư mục evidence/ sau khi thực thi tự động kịch bản scripts/run_security_tests.ps1 và scripts/benchmark.ps1 (đã lọc mã màu ANSI và các dòng cảnh báo lặp lại để trình bày cô đọng, sắc nét).",
    )
    ev_dir = project_root / "evidence"

    # B.1 Test 1 (start from depth=1, strip base64 PEM body)
    t1_raw = _clean_log((ev_dir / "test1_openssl_s_client.log").read_text(encoding="utf-8"))
    t1_lines = []
    started = False
    in_pem = False
    for line in t1_raw.splitlines():
        if line.startswith("depth="):
            started = True
        if not started:
            continue
        if "-----BEGIN CERTIFICATE-----" in line:
            t1_lines.append("-----BEGIN CERTIFICATE----- [... Base64 PEM omitted ...] -----END CERTIFICATE-----")
            in_pem = True
            continue
        if "-----END CERTIFICATE-----" in line:
            in_pem = False
            continue
        if not in_pem and not line.startswith("100000000A000000:error:"):
            t1_lines.append(line)
    add_code_block(
        doc,
        "\n".join(t1_lines),
        title="B.1. Nhật ký Test 1 — Xác minh bắt tay TLS 1.3 bằng openssl s_client (evidence/test1_openssl_s_client.log)",
        font_pt=7.6,
    )

    # B.2 Test 2a–2d compact authentic logs
    def _compact_neg_log(path: Path) -> str:
        raw = _clean_log(path.read_text(encoding="utf-8"))
        keep = []
        for line in raw.splitlines():
            if (
                line.startswith("=== TEST")
                or line.startswith("Server Args")
                or line.startswith("Client Args")
                or line.startswith("Client Exit")
                or line.startswith("[Client ")
                or line.strip().startswith("Status Code")
                or line.strip().startswith("Details")
            ):
                keep.append(line)
        return "\n".join(keep)

    neg_combined = "\n\n".join(
        _compact_neg_log(ev_dir / name)
        for name in (
            "test2a_fake_ca.log",
            "test2b_no_ca.log",
            "test2c_bad_san.log",
            "test2d_plaintext_to_tls.log",
        )
    )
    add_code_block(
        doc,
        neg_combined,
        title="B.2. Nhật ký Test 2a, 2b, 2c, 2d — 4 Kịch bản kiểm thử âm tính (evidence/test2*.log)",
        font_pt=7.6,
    )

    # B.3 Test 3a & 3b key TShark excerpts
    t3a_raw = _clean_log((ev_dir / "test3a_wireshark_no_tls.log").read_text(encoding="utf-8"))
    t3b_raw = _clean_log((ev_dir / "test3b_wireshark_tls.log").read_text(encoding="utf-8"))
    add_code_block(
        doc,
        "\n".join(t3a_raw.splitlines()[:26]),
        title="B.3. Trích xuất nhật ký TShark 5.0.0 chế độ No-TLS (evidence/test3a_wireshark_no_tls.log)",
        font_pt=7.4,
    )
    add_code_block(
        doc,
        "\n".join(t3b_raw.splitlines()[:24]),
        title="B.4. Trích xuất nhật ký TShark 5.0.0 chế độ TLS 1.3 (evidence/test3b_wireshark_tls.log)",
        font_pt=7.4,
    )

    # B.5 Test 4 benchmark
    t4_raw = _clean_log((ev_dir / "test4_benchmark.txt").read_text(encoding="utf-8"))
    add_code_block(
        doc,
        t4_raw,
        title="B.5. Nhật ký tổng hợp Benchmark hiệu năng No-TLS vs TLS 1.3 (evidence/test4_benchmark.txt)",
        font_pt=7.8,
    )

    # =========================================================================
    # PHỤ LỤC C — MÃ NGUỒN CỐT LÕI VÀ HƯỚNG DẪN TÁI LẬP THỰC NGHIỆM
    # =========================================================================
    add_heading(doc, "PHỤ LỤC C. MÃ NGUỒN CỐT LÕI VÀ HƯỚNG DẪN TÁI LẬP THỰC NGHIỆM", level=1, page_break_before=True)
    add_body_p(
        doc,
        "Phụ lục này cung cấp đầy đủ mã nguồn 4 mô-đun Python cốt lõi trong thư mục src/ cùng trình tự lệnh PowerShell giúp giảng viên và sinh viên tái lập trọn vẹn toàn bộ hệ thống trên máy tính độc lập chỉ trong vòng chưa tới 2 phút.",
    )
    src_dir = project_root / "src"
    for fname, title in (
        ("dataset.py", "C.1. Mã nguồn phân hoạch dữ liệu Iris StratifiedKFold (src/dataset.py)"),
        ("model.py", "C.2. Mã nguồn mô hình LogisticRegression và trích xuất tham số (src/model.py)"),
        ("server.py", "C.3. Mã nguồn Flower Server hỗ trợ OpenSSL TLS 1.3 (src/server.py)"),
        ("client.py", "C.4. Mã nguồn Flower Client xác thực chứng chỉ X.509v3 (src/client.py)"),
    ):
        add_code_block(
            doc,
            (src_dir / fname).read_text(encoding="utf-8"),
            title=title,
            font_pt=7.2,
        )

    add_code_block(
        doc,
        """# Bước 1: Tải mã nguồn từ GitHub và tạo môi trường Python ảo
git clone https://github.com/ThuanTran161/IE105.git
cd IE105
python -m venv .venv
.\\.venv\\Scripts\\pip.exe install -r requirements.txt

# Bước 2: Sinh mới toàn bộ hạ tầng PKI X.509v3 bằng OpenSSL 3.2.1
powershell -ExecutionPolicy Bypass -File scripts\\generate_certs.ps1

# Bước 3: Chạy thử nghiệm 1 phiên Học liên kết có bật TLS 1.3
powershell -ExecutionPolicy Bypass -File scripts\\run_demo.ps1 -TLS -Rounds 3

# Bước 4: Tự động chạy toàn bộ Test 1 (s_client), Test 2a–2d và Test 3a–3b (Wireshark/TShark)
powershell -ExecutionPolicy Bypass -File scripts\\run_security_tests.ps1

# Bước 5: Tự động chạy Benchmark hiệu năng 3 lần × 5 vòng (Test 4)
powershell -ExecutionPolicy Bypass -File scripts\\benchmark.ps1""",
        title="C.5. Trình tự lệnh PowerShell tái lập toàn bộ thực nghiệm từ đầu (End-to-End Reproduction)",
        font_pt=7.8,
    )
