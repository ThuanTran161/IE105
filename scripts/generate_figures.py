"""Generate all high-resolution figures (diagrams, terminal evidence, Wireshark comparison, benchmark chart) for IE105 report & slides."""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EVIDENCE_DIR = PROJECT_ROOT / "evidence"
FIG_DIR = EVIDENCE_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Arial"]
plt.rcParams["axes.unicode_minus"] = False


def draw_box(ax, x, y, w, h, title, body="", fc="#EFF6FF", ec="#1D4ED8", title_color="#0F172A", body_color="#334155", title_size=10.5, body_size=8.6, lw=1.8):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.015,rounding_size=0.02",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=2
    )
    ax.add_patch(box)
    if body:
        ax.text(x + w / 2, y + h * 0.72, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=3)
        ax.text(x + w / 2, y + h * 0.32, body, ha="center", va="center",
                fontsize=body_size, color=body_color, linespacing=1.35, zorder=3)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=3)


def draw_arrow(ax, x1, y1, x2, y2, color="#1E293B", lw=1.8, style="<->", ls="-", label="", lx=None, ly=None, label_bg="white"):
    arrow = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle=style, mutation_scale=14,
        color=color, linewidth=lw, linestyle=ls, zorder=4
    )
    ax.add_patch(arrow)
    if label:
        tx = (x1 + x2) / 2 if lx is None else lx
        ty = (y1 + y2) / 2 if ly is None else ly
        ax.text(
            tx, ty, label, ha="center", va="center", fontsize=8.2, fontweight="bold",
            color=color, zorder=5,
            bbox=dict(boxstyle="round,pad=0.22", facecolor=label_bg, edgecolor=color, lw=0.9)
        )


def build_fig1_architecture() -> None:
    fig, ax = plt.subplots(figsize=(12, 6.9), dpi=220)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.96, "KIẾN TRÚC GIAO TIẾP AN TOÀN TRONG FLOWER (FEDERATED LEARNING) VỚI OPENSSL TLS 1.3",
            ha="center", va="center", fontsize=12.4, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.92, "Triển khai Server-side TLS (1-way TLS) trên kênh truyền gRPC/HTTP2 — Đảm bảo Confidentiality, Integrity & Server Authentication",
            ha="center", va="center", fontsize=9.1, color="#475569")

    # Zone 1: Offline PKI (Top)
    pki_zone = FancyBboxPatch((0.03, 0.69), 0.94, 0.195, boxstyle="round,pad=0.01,rounding_size=0.02",
                              facecolor="#FFFBEB", edgecolor="#D97706", linewidth=1.4, linestyle="--", zorder=1)
    ax.add_patch(pki_zone)
    ax.text(0.045, 0.86, "TẦNG HẠ TẦNG KHÓA CÔNG KHAI (PKI — OpenSSL 3.2.1)", fontsize=8.9, fontweight="bold", color="#B45309")

    draw_box(ax, 0.06, 0.71, 0.26, 0.12,
             "Self-signed Root CA",
             "ca.key (RSA 4096) | ca.crt (X.509v3)\nCA:TRUE, pathlen:0, keyCertSign",
             fc="#FEF3C7", ec="#D97706", title_color="#92400E")

    draw_box(ax, 0.40, 0.71, 0.26, 0.12,
             "Chứng chỉ Server (X.509v3)",
             "server.key (RSA 2048) | server.crt\nSAN: localhost, 127.0.0.1 | EKU: serverAuth",
             fc="#DCFCE7", ec="#15803D", title_color="#166534")

    draw_box(ax, 0.72, 0.71, 0.22, 0.12,
             "Chứng chỉ Kiểm thử Âm tính",
             "fake_ca.crt (CA giả mạo)\nserver_bad_san.crt (sai SAN)",
             fc="#FEE2E2", ec="#DC2626", title_color="#991B1B")

    draw_arrow(ax, 0.32, 0.77, 0.40, 0.77, color="#B45309", style="->", label="Ký CSR\n(SHA-256)", ly=0.805)
    draw_arrow(ax, 0.66, 0.77, 0.72, 0.77, color="#DC2626", style="->", ls="--")

    # Zone 2: Runtime FL Network (Bottom)
    net_zone = FancyBboxPatch((0.03, 0.04), 0.94, 0.56, boxstyle="round,pad=0.01,rounding_size=0.02",
                              facecolor="#F8FAFC", edgecolor="#64748B", linewidth=1.3, zorder=1)
    ax.add_patch(net_zone)
    ax.text(0.50, 0.576, "TẦNG HUẤN LUYỆN HỌC LIÊN KẾT (Flower 1.46.0 + gRPC 1.86.0 trên 127.0.0.1:8080)",
            ha="center", va="center", fontsize=8.9, fontweight="bold", color="#1E293B")

    draw_box(ax, 0.06, 0.17, 0.27, 0.36,
             "Flower Server (src/server.py)",
             "• Chiến lược tổng hợp: FedAvg\n• Cổng lắng nghe: 127.0.0.1:8080\n• Nạp bộ chứng chỉ TLS:\n   (ca.crt, server.crt, server.key)\n• Đánh giá Accuracy tập Iris\n• Từ chối kết nối Plaintext",
             fc="#DBEAFE", ec="#1D4ED8", title_color="#1E3A8A", body_size=8.4)

    draw_box(ax, 0.39, 0.32, 0.23, 0.21,
             "Kênh mã hóa TLS 1.3",
             "Giao thức: TLSv1.3 (1-RTT)\nCipher: ChaCha20-Poly1305\nKey Exchange: X25519 (PFS)\nToàn bộ trọng số & metrics\nlà Application Data",
             fc="#ECFDF5", ec="#059669", title_color="#065F46", body_size=8.3)

    draw_box(ax, 0.39, 0.065, 0.23, 0.17,
             "Kẻ nghe lén / Wireshark",
             "• No-TLS: Thấy rõ gRPC/HTTP2\n   và CLIENT_0_SECRET_METRICS\n• TLS 1.3: Chỉ thấy Ciphertext\n   (0 chuỗi plaintext bị lộ)",
             fc="#FEF2F2", ec="#DC2626", title_color="#991B1B", body_size=8.1)

    draw_box(ax, 0.68, 0.34, 0.26, 0.19,
             "Flower Client 0 (src/client.py)",
             "• Dữ liệu cục bộ: Iris Partition 0 (60 mẫu)\n• Mô hình: LogisticRegression\n• Tin cậy: root_certificates = ca.crt\n• Xác thực chữ ký CA + SAN + EKU",
             fc="#EFF6FF", ec="#2563EB", title_color="#1E40AF", body_size=8.1)

    draw_box(ax, 0.68, 0.085, 0.26, 0.19,
             "Flower Client 1 (src/client.py)",
             "• Dữ liệu cục bộ: Iris Partition 1 (60 mẫu)\n• Mô hình: LogisticRegression\n• Tin cậy: root_certificates = ca.crt\n• Xác thực chữ ký CA + SAN + EKU",
             fc="#EFF6FF", ec="#2563EB", title_color="#1E40AF", body_size=8.1)

    # Clean non-overlapping PKI -> Runtime arrows in the middle corridor (y=0.61..0.69)
    draw_arrow(ax, 0.45, 0.71, 0.20, 0.535, color="#15803D", style="->", ls="--",
               label="Cấp server.crt + server.key", lx=0.25, ly=0.642, label_bg="#F0FDF4")
    draw_arrow(ax, 0.25, 0.71, 0.78, 0.535, color="#D97706", style="->", ls="--",
               label="Phân phối Root CA (ca.crt)", lx=0.73, ly=0.642, label_bg="#FFFBEB")

    draw_arrow(ax, 0.33, 0.425, 0.39, 0.425, color="#059669", lw=2.2)
    draw_arrow(ax, 0.62, 0.445, 0.68, 0.445, color="#059669", lw=2.2)
    draw_arrow(ax, 0.62, 0.385, 0.68, 0.185, color="#059669", lw=2.2)
    draw_arrow(ax, 0.505, 0.235, 0.505, 0.32, color="#DC2626", style="->", ls=":",
               label="Bắt gói Loopback", lx=0.505, ly=0.278, label_bg="#FEF2F2")

    plt.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig1_architecture.png", dpi=220, facecolor="white")
    plt.close(fig)


def build_fig2_tls13_handshake() -> None:
    fig, ax = plt.subplots(figsize=(11.5, 6.4), dpi=220)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.955, "QUY TRÌNH BẮT TAY TLS 1.3 (1-RTT) & XÁC THỰC CHỨNG CHỈ TRONG FLOWER",
            ha="center", va="center", fontsize=12.5, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.915, "Ghi nhận thực tế bằng OpenSSL 3.2.1 & Wireshark 5.0.0: X25519 + RSA-PSS (SHA-256) + TLS_CHACHA20_POLY1305_SHA256",
            ha="center", va="center", fontsize=9.0, color="#475569")

    cx, sx = 0.22, 0.78
    draw_box(ax, cx - 0.14, 0.80, 0.28, 0.08, "Flower Client (gRPC)", "Tin cậy Root CA (ca.crt)", fc="#DBEAFE", ec="#1D4ED8", title_size=10, body_size=8.4)
    draw_box(ax, sx - 0.14, 0.80, 0.28, 0.08, "Flower Server (127.0.0.1:8080)", "Sở hữu server.crt + server.key", fc="#DCFCE7", ec="#15803D", title_size=10, body_size=8.4)

    ax.plot([cx, cx], [0.06, 0.80], color="#64748B", lw=1.6, ls="--", zorder=1)
    ax.plot([sx, sx], [0.06, 0.80], color="#64748B", lw=1.6, ls="--", zorder=1)

    enc_box = FancyBboxPatch((0.15, 0.075), 0.70, 0.26, boxstyle="round,pad=0.01,rounding_size=0.015",
                             facecolor="#F0FDF4", edgecolor="#16A34A", lw=1.3, ls=":", zorder=0)
    ax.add_patch(enc_box)
    ax.text(0.835, 0.09, "Vùng mã hóa AEAD (ChaCha20-Poly1305) — Đảm bảo Confidentiality & Integrity",
            ha="right", va="bottom", fontsize=8.0, fontweight="bold", color="#15803D")

    steps = [
        (0.73, cx, sx, "#1D4ED8", "->", "1. TCP 3-Way Handshake (SYN / SYN-ACK / ACK)", "#EFF6FF"),
        (0.64, cx, sx, "#2563EB", "->", "2. ClientHello (TLSv1.3, Cipher Suites, Key Share X25519, SNI)", "#EFF6FF"),
        (0.51, sx, cx, "#059669", "->", "3. ServerHello (X25519 + TLS_CHACHA20_POLY1305_SHA256)\n+ [MÃ HÓA]: EncryptedExtensions, Certificate (server.crt),\n   CertificateVerify (RSA-PSS/SHA256), Finished", "#ECFDF5"),
        (0.285, cx, sx, "#059669", "->", "5. ChangeCipherSpec + [MÃ HÓA] Client Finished", "#ECFDF5"),
        (0.175, cx, sx, "#0F766E", "<->", "6. Application Data (gRPC/HTTP2 mã hóa hoàn toàn)\nTrao đổi trọng số LogisticRegression (coef_, intercept_) & metrics", "#CCFBF1"),
    ]

    for y, x1, x2, col, st, txt, bg in steps:
        draw_arrow(ax, x1, y, x2, y, color=col, lw=2.0, style=st, label=txt, ly=y + 0.004, label_bg=bg)

    draw_box(ax, 0.03, 0.345, 0.40, 0.115,
             "4. Client Xác thực Chứng chỉ (PKI Check)",
             "• Chuỗi tin cậy: server.crt do ca.crt ký? (Sai -> Test 2a/2b lỗi)\n• SAN khớp 127.0.0.1 / localhost? (Sai -> Test 2c lỗi)\n• EKU=serverAuth, còn hạn, khớp chữ ký RSA-PSS?",
             fc="#FEF3C7", ec="#D97706", title_color="#92400E", body_size=7.9)

    plt.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig2_tls13_handshake.png", dpi=220, facecolor="white")
    plt.close(fig)


def render_terminal_card(title: str, subtitle: str, panels: list[tuple[str, str, str]], out_path: Path, figsize=(12, 7.6)) -> None:
    fig = plt.figure(figsize=figsize, dpi=220, facecolor="#0F172A")
    fig.text(0.03, 0.96, title, fontsize=12.4, fontweight="bold", color="#F8FAFC", family="Segoe UI")
    fig.text(0.03, 0.926, subtitle, fontsize=8.9, color="#94A3B8", family="Segoe UI")

    n = len(panels)
    if n == 2:
        grid = [(0.03, 0.485, 0.94, 0.405), (0.03, 0.03, 0.94, 0.425)]
    elif n == 4:
        grid = [
            (0.03, 0.48, 0.46, 0.41), (0.51, 0.48, 0.46, 0.41),
            (0.03, 0.03, 0.46, 0.42), (0.51, 0.03, 0.46, 0.42),
        ]
    else:
        grid = [(0.03, 0.04, 0.94, 0.85)]

    for (hdr, body, accent), (gx, gy, gw, gh) in zip(panels, grid):
        ax = fig.add_axes([gx, gy, gw, gh])
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")
        bg = FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.005,rounding_size=0.025",
                            facecolor="#1E293B", edgecolor=accent, linewidth=1.6)
        ax.add_patch(bg)
        hbar = FancyBboxPatch((0.003, 0.86), 0.994, 0.135, boxstyle="round,pad=0.002,rounding_size=0.02",
                              facecolor="#0F172A", edgecolor="none")
        ax.add_patch(hbar)
        ax.text(0.025, 0.927, hdr, fontsize=9.2, fontweight="bold", color=accent, va="center", family="Segoe UI")
        ax.text(0.025, 0.825, body, fontsize=7.6 if n == 4 else 7.8, color="#E2E8F0",
                va="top", ha="left", family="Consolas", linespacing=1.28)

    fig.savefig(out_path, dpi=220, facecolor="#0F172A")
    plt.close(fig)


def build_fig3_pki_and_sclient() -> None:
    sclient_raw = (EVIDENCE_DIR / "test1_openssl_s_client.log").read_text(encoding="utf-8", errors="replace")
    keep_prefixes = (
        "depth=", "verify return:", "CONNECTED", " 0 s:", "   i:", "   a:PKEY:",
        "   v:NotBefore:", "No client certificate",
        "Peer signing", "Peer signature", "Server Temp Key", "SSL handshake",
        "Verification:", "New, TLSv", "Server public key", "Verify return code"
    )
    sclient_lines = [ln for ln in sclient_raw.splitlines() if ln.startswith(keep_prefixes)]
    sclient_snippet = "$ echo Q | openssl s_client -connect 127.0.0.1:8080 -servername localhost -CAfile certs/ca.crt\n" + "\n".join(sclient_lines)

    pki_snippet = (
        "$ powershell -ExecutionPolicy Bypass -File .\\scripts\\generate_certs.ps1\n"
        "Using OpenSSL: C:\\Program Files\\Git\\usr\\bin\\openssl.exe  (OpenSSL 3.2.1 30 Jan 2024)\n"
        "subject=C=VN, ST=HCM, L=ThuDuc, O=UIT-IE105, OU=FlowerServer, CN=localhost\n"
        "issuer=C=VN, ST=HCM, L=ThuDuc, O=UIT-IE105, OU=InfoSec, CN=Flower-Root-CA\n"
        "X509v3 Basic Constraints: critical  ->  CA:FALSE\n"
        "X509v3 Key Usage: critical          ->  Digital Signature, Key Encipherment\n"
        "X509v3 Extended Key Usage           ->  TLS Web Server Authentication\n"
        "X509v3 Subject Alternative Name     ->  DNS:localhost, IP Address:127.0.0.1\n"
        "\n"
        "$ openssl verify -CAfile certs/ca.crt certs/server.crt\n"
        "D:\\IE105\\certs\\server.crt: OK\n"
        "server.crt pubkey SHA256: aee753ff7b303c2b382011b4f9d80bcb261c9787b54eef9003d828cd9253d257\n"
        "server.key pubkey SHA256: aee753ff7b303c2b382011b4f9d80bcb261c9787b54eef9003d828cd9253d257  [MATCH OK]\n"
        "\n"
        "$ openssl verify -CAfile certs/fake_ca.crt certs/server.crt\n"
        "error 20 at 0 depth lookup: unable to get local issuer certificate  [EXPECTED FAILURE OK]"
    )

    render_terminal_card(
        "MINH CHỨNG OPENSSL 3.2.1: XÁC MINH CHỨNG CHỈ X.509v3 & BẮT TAY TLS 1.3 (TEST 1)",
        "Kết quả trích xuất trực tiếp từ scripts/generate_certs.ps1 và evidence/test1_openssl_s_client.log",
        [
            ("1. Kiểm chứng chứng chỉ Server (SAN, EKU, Chain & Khớp Public Key)", pki_snippet, "#38BDF8"),
            ("2. Kiểm chứng bắt tay TLS 1.3 trực tiếp tới Flower Server (openssl s_client)", sclient_snippet, "#34D399"),
        ],
        FIG_DIR / "fig3_pki_and_sclient.png",
        figsize=(12, 7.9),
    )


def extract_neg_snippet(log_name: str, max_line_len: int = 72) -> str:
    txt = (EVIDENCE_DIR / log_name).read_text(encoding="utf-8", errors="replace")
    lines = []
    for ln in txt.splitlines():
        if any(k in ln for k in ("Server Args", "Client Args", "Client Exit", "Flower FL Client", "Trusted CA", "CONNECTION REJECTED", "Status Code", "Details")):
            s = ln.strip()
            while len(s) > max_line_len:
                lines.append(s[:max_line_len])
                s = "    " + s[max_line_len:]
            lines.append(s)
    return "\n".join(lines[:14])


def build_fig4_negative_tests() -> None:
    render_terminal_card(
        "MINH CHỨNG 4 KỊCH BẢN KIỂM THỬ ÂM TÍNH (CHỐNG GIẢ MẠO SERVER & HẠ CẤP GIAO THỨC)",
        "Tất cả 4 kịch bản tấn công/sai cấu hình đều bị Flower gRPC/TLS từ chối tức thì (exit code = 1)",
        [
            ("TEST 2a: Sai CA tin cậy (fake_ca.crt) — Từ chối MITM", extract_neg_snippet("test2a_fake_ca.log"), "#F87171"),
            ("TEST 2b: Thiếu CA tự ký (System Store) — Từ chối Self-signed", extract_neg_snippet("test2b_no_ca.log"), "#FB923C"),
            ("TEST 2c: Sai SAN (wrong-domain.local) — Chống mạo danh tên miền", extract_neg_snippet("test2c_bad_san.log"), "#FBBF24"),
            ("TEST 2d: Client Plaintext -> Server TLS — Chống hạ cấp giao thức", extract_neg_snippet("test2d_plaintext_to_tls.log"), "#C084FC"),
        ],
        FIG_DIR / "fig4_negative_tests.png",
        figsize=(12.5, 7.6),
    )


def build_fig5_wireshark_comparison() -> None:
    no_tls_block = (
        "Capture: evidence/no_tls_capture.pcapng (22,476 bytes | \\Device\\NPF_Loopback)\n"
        "Filter : -d tcp.port==8080,http2 -Y 'frame contains \"CLIENT_0_SECRET_METRICS_DEMO\"'\n"
        "Result : 6 PACKETS MATCHED (PLAINTEXT LEAKED!)\n"
        "\n"
        "No.  Time      Source -> Dest        Proto                 Len  Info\n"
        " 47  6.310269  127.0.0.1 -> 127.0.0.1 HTTP2                273  HEADERS[1]: POST /flwr.proto.FlowerService/Join\n"
        " 71  6.333999  127.0.0.1 -> 127.0.0.1 GRPC/PB(<UNKNOWN>)   549  DATA[1] (GRPC) (PROTOBUF)  [fit() round 1]\n"
        " 81  6.349834  127.0.0.1 -> 127.0.0.1 GRPC/PB(<UNKNOWN>)   173  DATA[1] (GRPC) (PROTOBUF)  [evaluate() round 1]\n"
        "\n"
        "Hex + ASCII Dump — Packet #81 (LỘ NGUYÊN VĂN METRICS & ĐỘ CHÍNH XÁC):\n"
        "0040  00 01 00 00 00 00 59 2a 57 0a 09 12 07 53 75 63   ......Y*W....Suc\n"
        "0050  63 65 73 73 15 34 56 65 3e 18 1e 22 2c 0a 0a 63   cess.4Ve>..\",..c\n"
        "0060  6c 69 65 6e 74 5f 74 61 67 12 1e 72 1c 43 4c 49   lient_tag..r.CLI\n"
        "0070  45 4e 54 5f 30 5f 53 45 43 52 45 54 5f 4d 45 54   ENT_0_SECRET_MET\n"
        "0080  52 49 43 53 5f 44 45 4d 4f 22 15 0a 08 61 63 63   RICS_DEMO\"...acc\n"
        "0090  75 72 61 63 79 12 09 09 de dd dd dd dd dd ed 3f   uracy..........?"
    )

    tls_block = (
        "Capture: evidence/tls_capture.pcapng (34,484 bytes | \\Device\\NPF_Loopback)\n"
        "Filter : -d tcp.port==8080,tls -Y 'frame contains \"CLIENT_0_SECRET_METRICS_DEMO\"'\n"
        "Result : 0 PACKETS MATCHED (100% ENCRYPTED — KHÔNG LỘ DỮ LIỆU!)\n"
        "\n"
        "No.  Time      Source -> Dest        Proto    Len  Info\n"
        " 33  6.602868  127.0.0.1 -> 127.0.0.1 TLSv1.2 1489 Client Hello (negotiating TLS 1.3)\n"
        " 35  6.604915  127.0.0.1 -> 127.0.0.1 TLSv1.3 2890 Server Hello, Change Cipher Spec, Application Data\n"
        " 37  6.605695  127.0.0.1 -> 127.0.0.1 TLSv1.3  108 Change Cipher Spec, Application Data\n"
        " 98  6.638741  127.0.0.1 -> 127.0.0.1 TLSv1.3  195 Application Data  [evaluate() đã mã hóa AEAD]\n"
        "\n"
        "Hex + ASCII Dump — Packet #98 (HEADER TLS 17 03 03 + BẢN MÃ HOÀN TOÀN NGẪU NHIÊN):\n"
        "0020  a9 27 f9 49 50 18 00 ee 35 5a 00 00 17 03 03 00   .'.IP...5Z......\n"
        "0030  92 9c 3c 60 c1 3f 6c ae a2 23 d4 b8 f3 68 b1 27   ..<`.?l..#...h.'\n"
        "0040  fd 43 be 9d 53 77 1b d5 e3 44 af d4 40 a3 e8 7d   .C..Sw...D..@..}\n"
        "0050  5c 4b f9 e2 16 34 64 ed 68 48 e5 9a 64 ec 0f 3a   \\K...4d.hH..d..:\n"
        "0060  87 1d f9 0a b2 f1 42 6a 9f 74 fc 49 25 37 8c 10   ......Bj.t.I%7.."
    )

    render_terminal_card(
        "SO SÁNH PHÂN TÍCH GÓI TIN WIRESHARK / TSHARK 5.0.0: NO-TLS (PLAINTEXT) vs TLS 1.3 (ENCRYPTED)",
        "Bắt trực tiếp trên Npcap Loopback (tcp port 8080) — Trích từ no_tls_capture.pcapng & tls_capture.pcapng",
        [
            ("CHẾ ĐỘ NO-TLS (KHÔNG MÃ HÓA) — LỘ 6 GÓI PLAINTEXT (client_tag + accuracy)", no_tls_block, "#F87171"),
            ("CHẾ ĐỘ TLS 1.3 (BẬT OPENSSL TLS) — 0 GÓI PLAINTEXT (100% APPLICATION DATA)", tls_block, "#34D399"),
        ],
        FIG_DIR / "fig5_wireshark_comparison.png",
        figsize=(12.5, 8.0),
    )


def build_fig6_benchmark_chart() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=220)
    fig.patch.set_facecolor("white")

    labels = ["Run #1", "Run #2", "Run #3", "Trung bình"]
    no_tls_times = [4.2182, 4.0082, 3.9158, 4.0474]
    tls_times    = [4.0468, 3.9952, 3.8299, 3.9573]

    x = range(len(labels))
    w = 0.35
    b1 = ax1.bar([i - w / 2 for i in x], no_tls_times, width=w, label="No-TLS (Plaintext)", color="#94A3B8", edgecolor="#475569")
    b2 = ax1.bar([i + w / 2 for i in x], tls_times,    width=w, label="TLS 1.3 (OpenSSL)",  color="#10B981", edgecolor="#047857")

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.06, f"{h:.2f}s",
                     ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#1E293B")

    ax1.set_xticks(list(x))
    ax1.set_xticklabels(labels, fontsize=9.5, fontweight="bold")
    ax1.set_ylabel("Thời gian thực thi 5 rounds (giây)", fontsize=9.5, fontweight="bold")
    ax1.set_title("So sánh thời gian huấn luyện (No-TLS vs TLS 1.3)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax1.set_ylim(0, 5.0)
    ax1.grid(axis="y", linestyle="--", alpha=0.45)
    ax1.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.8)

    rounds = [1, 2, 3, 4, 5]
    acc_pct = [93.33, 93.33, 93.33, 93.33, 93.33]
    loss_vals = [0.2240, 0.2239, 0.2239, 0.2239, 0.2239]

    ax2.plot(rounds, acc_pct, marker="o", linewidth=2.4, markersize=7, color="#2563EB", label="Accuracy — No-TLS & TLS 1.3 (93.33%)")
    ax2.set_xticks(rounds)
    ax2.set_xlabel("Vòng huấn luyện Federated Learning (Round)", fontsize=9.5, fontweight="bold")
    ax2.set_ylabel("Độ chính xác tập kiểm thử (%)", fontsize=9.5, fontweight="bold", color="#1D4ED8")
    ax2.set_ylim(85, 100)
    ax2.grid(True, linestyle="--", alpha=0.45)
    ax2.set_title("Độ chính xác & Hàm mất mát qua 5 vòng FedAvg", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)

    ax2b = ax2.twinx()
    ax2b.plot(rounds, loss_vals, marker="s", linewidth=2.0, markersize=6, linestyle="--", color="#DC2626", label="Log Loss (0.2239)")
    ax2b.set_ylabel("Distributed Log Loss", fontsize=9.5, fontweight="bold", color="#B91C1C")
    ax2b.set_ylim(0.15, 0.35)

    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax2b.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.2)

    fig.suptitle("KẾT QUẢ THỰC NGHIỆM HIỆU NĂNG & ĐỘ CHÍNH XÁC (3 LẦN × 5 ROUNDS, 2 CLIENTS, TẬP IRIS)",
                 fontsize=11.5, fontweight="bold", color="#0F172A", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(FIG_DIR / "fig6_benchmark_chart.png", dpi=220, facecolor="white")
    plt.close(fig)


def build_fig7_pki_chain_detail() -> None:
    fig, ax = plt.subplots(figsize=(12, 6.4), dpi=220)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.955, "MÔ HÌNH CHUỖI TIN CẬY PKI (X.509v3) & LIÊN KẾT ĐỊNH DANH KHÓA SKI / AKI",
            ha="center", va="center", fontsize=12.0, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.915, "Đối chiếu thông số trích xuất thực tế từ OpenSSL 3.2.1 (certs/ca.crt, server.crt, server_bad_san.crt, fake_ca.crt)",
            ha="center", va="center", fontsize=8.9, color="#475569")

    # Trusted Root CA (Top Left)
    draw_box(
        ax, 0.05, 0.62, 0.44, 0.235,
        "Self-Signed Root CA  (certs/ca.crt)",
        "Subject = Issuer: CN=Flower-Root-CA, O=UIT-IE105\n"
        "Khóa: RSA 4096-bit | Hạn: 10 năm (2026 – 2036)\n"
        "BasicConstraints: CA:TRUE, pathlen:0 | KeyUsage: keyCertSign\n"
        "SKI = AKI: 8D:3E:71:D7:AF:19:27:6A:...10:B8:84:D6",
        fc="#FEF3C7", ec="#D97706", title_color="#92400E", body_size=8.3,
    )

    # Untrusted Fake CA (Top Right)
    draw_box(
        ax, 0.57, 0.62, 0.38, 0.235,
        "CA Giả mạo — Kiểm thử MITM (fake_ca.crt)",
        "Subject = Issuer: CN=Fake-Root-CA, O=AttackerOrg\n"
        "Khóa: RSA 2048-bit | Độc lập hoàn toàn với ca.key\n"
        "Serial: 53F30319...F2B6B4B1\n"
        "Kết quả verify server.crt: ERROR 20 (Từ chối — Test 2a)",
        fc="#FEF2F2", ec="#DC2626", title_color="#991B1B", body_size=8.3,
    )

    # Valid Server Cert (Bottom Left)
    draw_box(
        ax, 0.05, 0.24, 0.44, 0.255,
        "Chứng chỉ Flower Server chuẩn (server.crt)",
        "Subject: CN=localhost, OU=FlowerServer, O=UIT-IE105\n"
        "Khóa: RSA 2048-bit (SHA-256) | Serial: ...DB60767D\n"
        "AKI: 8D:3E:71:D7:AF:19:27:6A:... (KHỚP 100% Root CA SKI)\n"
        "CA:FALSE | EKU: serverAuth | SAN: localhost, 127.0.0.1",
        fc="#ECFDF5", ec="#059669", title_color="#065F46", body_size=8.3,
    )

    # Bad SAN Server Cert (Bottom Right)
    draw_box(
        ax, 0.57, 0.24, 0.38, 0.255,
        "Chứng chỉ Sai SAN — Kiểm thử (server_bad_san.crt)",
        "Issuer: CN=Flower-Root-CA (Do Root CA thật ký)\n"
        "Serial: ...DB60767E (Tăng tuần tự bởi ca.srl)\n"
        "SAN: DNS:wrong-domain.local (KHÔNG khớp 127.0.0.1)\n"
        "Kết quả Client TLS: Hostname Check Failed (Test 2c)",
        fc="#FFF7ED", ec="#EA580C", title_color="#9A3412", body_size=8.3,
    )

    # Arrows
    draw_arrow(ax, 0.27, 0.62, 0.27, 0.495, color="#059669", style="->",
               label="Ký số SHA-256 (AKI = CA SKI)  ->  VERIFY OK", lx=0.27, ly=0.558, label_bg="#ECFDF5")
    draw_arrow(ax, 0.44, 0.62, 0.72, 0.495, color="#EA580C", style="->", ls="--",
               label="Ký bởi Root CA nhưng sai SAN (Test 2c)", lx=0.75, ly=0.558, label_bg="#FFF7ED")
    draw_arrow(ax, 0.62, 0.62, 0.44, 0.495, color="#DC2626", style="->", ls=":",
               label="Chữ ký không khớp (Test 2a)", lx=0.53, ly=0.558, label_bg="#FEF2F2")

    # Verification pipeline bar at bottom
    bar = FancyBboxPatch((0.05, 0.045), 0.90, 0.13, boxstyle="round,pad=0.01,rounding_size=0.015",
                         facecolor="#EFF6FF", edgecolor="#1D4ED8", linewidth=1.4, zorder=2)
    ax.add_patch(bar)
    ax.text(0.50, 0.140, "QUY TRÌNH XÁC MINH 5 LỚP TẠI FLOWER CLIENT (gRPC / BoringSSL)",
            ha="center", va="center", fontsize=9.6, fontweight="bold", color="#1E3A8A", zorder=3)
    ax.text(0.50, 0.082,
            "[1] Chuỗi CA & Chữ ký (ca.crt)   ->   [2] Thời hạn (notBefore/notAfter)   ->   [3] BasicConstraints & EKU=serverAuth   ->   [4] SAN khớp 127.0.0.1/localhost   ->   [5] Chữ ký phiên RSA-PSS",
            ha="center", va="center", fontsize=8.3, fontweight="bold", color="#0F172A", zorder=3)

    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig7_pki_chain_detail.png", dpi=220, facecolor="white")
    plt.close(fig)


def build_fig8_pcap_traffic_stats() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.9), dpi=220)
    fig.patch.set_facecolor("white")

    # Left: Wire traffic & capture size comparison (3 rounds FL, 2 clients)
    categories = ["Tổng số gói tin\n(Frames)", "Lưu lượng dây\n(KB — io,phs)", "Dung lượng tệp\n(.pcapng — KB)"]
    no_tls_vals = [144, 17.31, 22.48]
    tls_vals = [160, 28.81, 34.48]

    x = range(len(categories))
    w = 0.34
    b1 = ax1.bar([i - w / 2 for i in x], no_tls_vals, width=w, color="#94A3B8", edgecolor="#334155", label="No-TLS (Plaintext)")
    b2 = ax1.bar([i + w / 2 for i in x], tls_vals, width=w, color="#0D9488", edgecolor="#115E59", label="TLS 1.3 (OpenSSL)")

    # Since frames (144/160) vs KB (17-34) differ in scale, normalize nicely with two subplots:
    plt.close(fig)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.9), dpi=220)
    fig.patch.set_facecolor("white")

    # Left: Packet dissection breakdown (Frames count)
    cats1 = ["Tổng gói\nTCP/IP", "Gói tầng\nHTTP/2", "Gói gRPC/\nProtobuf lộ", "Gói tầng\nTLS 1.3", "Lộ chuỗi\nnhạy cảm"]
    notls_f = [144, 53, 26, 0, 6]
    tls_f = [160, 0, 0, 60, 0]
    x1 = range(len(cats1))
    w = 0.36
    bars1 = ax1.bar([i - w / 2 for i in x1], notls_f, width=w, color="#EF4444", alpha=0.82, edgecolor="#991B1B", label="No-TLS (Plaintext)")
    bars2 = ax1.bar([i + w / 2 for i in x1], tls_f, width=w, color="#0D9488", alpha=0.90, edgecolor="#115E59", label="TLS 1.3 (OpenSSL)")
    for b in bars1:
        h = b.get_height()
        ax1.text(b.get_x() + b.get_width() / 2, h + 2.8, f"{int(h)}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#991B1B")
    for b in bars2:
        h = b.get_height()
        ax1.text(b.get_x() + b.get_width() / 2, h + 2.8, f"{int(h)}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0F766E")
    ax1.set_xticks(list(x1))
    ax1.set_xticklabels(cats1, fontsize=8.7, fontweight="bold")
    ax1.set_ylabel("Số lượng gói tin (Frames)", fontsize=9.3, fontweight="bold")
    ax1.set_title("Phân tích phân cấp giao thức (TShark io,phs — 3 vòng FL)", fontsize=10.2, fontweight="bold", color="#0F172A", pad=10)
    ax1.set_ylim(0, 185)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.6)

    # Right: Byte volume comparison (Wire bytes vs Payload vs File size)
    cats2 = ["Tổng lưu lượng\ntrên dây (Wire)", "Tầng ứng dụng\n(HTTP2 / TLS)", "Dung lượng tệp\n(.pcapng)"]
    notls_kb = [17.31, 13.12, 22.48]
    tls_kb = [28.81, 24.21, 34.48]
    x2 = range(len(cats2))
    bars3 = ax2.bar([i - w / 2 for i in x2], notls_kb, width=w, color="#64748B", edgecolor="#1E293B", label="No-TLS (Plaintext)")
    bars4 = ax2.bar([i + w / 2 for i in x2], tls_kb, width=w, color="#2563EB", edgecolor="#1E40AF", label="TLS 1.3 (OpenSSL)")
    for b in bars3:
        h = b.get_height()
        ax2.text(b.get_x() + b.get_width() / 2, h + 0.7, f"{h:.2f} KB", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color="#334155")
    for b in bars4:
        h = b.get_height()
        ax2.text(b.get_x() + b.get_width() / 2, h + 0.7, f"{h:.2f} KB", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color="#1E40AF")
    ax2.set_xticks(list(x2))
    ax2.set_xticklabels(cats2, fontsize=8.8, fontweight="bold")
    ax2.set_ylabel("Dung lượng dữ liệu (Kilobytes)", fontsize=9.3, fontweight="bold")
    ax2.set_title("Chi phí băng thông của bắt tay TLS 1.3 & bản ghi AEAD", fontsize=10.2, fontweight="bold", color="#0F172A", pad=10)
    ax2.set_ylim(0, 42)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.6)

    fig.suptitle("THỐNG KÊ ĐỊNH LƯỢNG GÓI TIN THỰC TẾ TỪ WIRESHARK / TSHARK 5.0.0 (NPF_LOOPBACK, CỔNG 8080)",
                 fontsize=11.0, fontweight="bold", color="#0F172A", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(FIG_DIR / "fig8_pcap_traffic_stats.png", dpi=220, facecolor="white")
    plt.close(fig)


def build_fig9_security_roadmap() -> None:
    fig, ax = plt.subplots(figsize=(12, 5.2), dpi=220)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.94, "LỘ TRÌNH NÂNG CẤP KIẾN TRÚC BẢO MẬT PHÒNG THỦ THEO CHIỀU SÂU (DEFENSE-IN-DEPTH)",
            ha="center", va="center", fontsize=11.6, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.89, "Từ Server-side TLS 1.3 (Đồ án hiện tại) tiến tới bảo vệ toàn diện cả danh tính Client, vòng đời PKI và quyền riêng tư dữ liệu",
            ha="center", va="center", fontsize=8.8, color="#475569")

    stages = [
        (
            "GIAI ĐOẠN 1 (HIỆN TẠI)\nServer-side TLS 1.3",
            "• PKI tự ký OpenSSL 3.2.1\n• Root CA RSA 4096 + SAN/EKU\n• Mã hóa AEAD ChaCha20-Poly1305\n• Chống Sniffing, MITM, Rogue Server\n• Chặn hạ cấp Plaintext",
            "#ECFDF5", "#059669", "#065F46",
        ),
        (
            "GIAI ĐOẠN 2\nMutual TLS & SuperNode Auth",
            "• Xác thực hai chiều (mTLS)\n• Cấp chứng chỉ riêng từng Client\n• Hoặc Flower SuperLink/SuperNode\n  kèm khóa công khai ECDSA\n• Ngăn Client lạ tham gia FL",
            "#EFF6FF", "#2563EB", "#1E3A8A",
        ),
        (
            "GIAI ĐOẠN 3\nQuản trị Vòng đời PKI",
            "• Triển khai CRL & OCSP Stapling\n• Thu hồi tức thì chứng chỉ bị lộ\n• Tự động xoay vòng khóa định kỳ\n• Tích hợp HashiCorp Vault /\n  cert-manager trên Kubernetes",
            "#FFFBEB", "#D97706", "#92400E",
        ),
        (
            "GIAI ĐOẠN 4\nBảo mật Tầng Mô hình",
            "• Differential Privacy (DP-SGD)\n  chống suy ngược Gradient Inversion\n• Secure Aggregation (SecAgg)\n  chống Server tò mò\n• Robust FedAvg chống đầu độc",
            "#F5F3FF", "#7C3AED", "#5B21B6",
        ),
    ]

    box_w = 0.200
    gap = 0.044
    start_x = 0.034
    for i, (title, body, fc, ec, tc) in enumerate(stages):
        x = start_x + i * (box_w + gap)
        box = FancyBboxPatch((x, 0.16), box_w, 0.65, boxstyle="round,pad=0.008,rounding_size=0.018",
                             facecolor=fc, edgecolor=ec, linewidth=1.8, zorder=2)
        ax.add_patch(box)
        hdr = FancyBboxPatch((x, 0.65), box_w, 0.16, boxstyle="round,pad=0.008,rounding_size=0.018",
                             facecolor=ec, edgecolor=ec, linewidth=1.0, zorder=3)
        ax.add_patch(hdr)
        ax.text(x + box_w / 2, 0.73, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color="white", zorder=4)
        ax.text(x + 0.012, 0.41, body, ha="left", va="center", fontsize=8.0, color="#1E293B", linespacing=1.55, zorder=4)
        if i < len(stages) - 1:
            draw_arrow(ax, x + box_w + 0.011, 0.48, x + box_w + gap - 0.011, 0.48, color="#475569", lw=2.2, style="->")

    ax.text(0.5, 0.06, "Mức độ phòng vệ tăng dần:  [Tầng Truyền tải: Bí mật & Toàn vẹn]   →   [Tầng Định danh: Zero-Trust Client]   →   [Tầng Vận hành: Tự động hóa PKI]   →   [Tầng AI: Quyền riêng tư dữ liệu]",
            ha="center", va="center", fontsize=8.4, fontweight="bold", color="#1E3A8A",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#F1F5F9", edgecolor="#94A3B8", lw=1.0))

    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig9_security_roadmap.png", dpi=220, facecolor="white")
    plt.close(fig)


def main() -> None:
    build_fig1_architecture()
    build_fig2_tls13_handshake()
    build_fig3_pki_and_sclient()
    build_fig4_negative_tests()
    build_fig5_wireshark_comparison()
    build_fig6_benchmark_chart()
    build_fig7_pki_chain_detail()
    build_fig8_pcap_traffic_stats()
    build_fig9_security_roadmap()
    for p in sorted(FIG_DIR.glob("fig*.png")):
        print(f"Generated: {p} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
