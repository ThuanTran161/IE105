"""Generate a 1080p HD Demo Video with real IE105 logs, Wireshark captures, and Vietnamese voiceover."""

from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts
import imageio_ffmpeg

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EVIDENCE_DIR = PROJECT_ROOT / "evidence"
FIG_DIR = EVIDENCE_DIR / "figures"
WORK_DIR = PROJECT_ROOT / ".demo_build_tmp"
OUTPUT_MP4 = PROJECT_ROOT / "Demo_IE105_Nhom10_Flower_OpenSSL_TLS.mp4"

W, H = 1920, 1080
FPS = 24
VOICE = "vi-VN-NamMinhNeural"

# Colors
NAVY_BG   = (15, 23, 42)
NAVY_BAR  = (22, 43, 77)
TERM_BG   = (12, 17, 29)
TERM_HDR  = (30, 41, 59)
WHITE     = (248, 250, 252)
SLATE_LT  = (203, 213, 225)
SLATE_DIM = (148, 163, 184)
TEAL      = (20, 184, 166)
CYAN      = (56, 189, 248)
GREEN     = (52, 211, 153)
RED       = (248, 113, 113)
AMBER     = (251, 191, 36)
BORDER    = (51, 65, 85)


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        f"C:/Windows/Fonts/{name}",
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


FONT_TITLE  = load_font("segoeuib.ttf", 48)
FONT_HERO   = load_font("segoeuib.ttf", 38)
FONT_H2     = load_font("segoeuib.ttf", 32)
FONT_H3     = load_font("segoeuib.ttf", 24)
FONT_BODY   = load_font("segoeui.ttf", 22)
FONT_SMALL  = load_font("segoeui.ttf", 19)
FONT_SUB    = load_font("segoeuib.ttf", 25)
FONT_MONO   = load_font("consola.ttf", 20)
FONT_MONOB  = load_font("consolab.ttf", 20)
FONT_MONOS  = load_font("consola.ttf", 17)


def draw_chrome(draw: ImageDraw.ImageDraw, scene_idx: int, total_scenes: int, header_title: str, subtitle: str) -> None:
    # Top bar
    draw.rectangle([0, 0, W, 76], fill=NAVY_BAR)
    draw.rectangle([0, 74, W, 78], fill=TEAL)
    draw.text((40, 20), f"DEMO THỰC NGHIỆM IE105 — NHÓM 10   |   {header_title}", font=FONT_H3, fill=WHITE)
    badge = f"PHẦN {scene_idx} / {total_scenes}"
    draw.rounded_rectangle([W - 210, 16, W - 36, 60], radius=10, fill=(13, 148, 136))
    draw.text((W - 186, 23), badge, font=FONT_H3, fill=WHITE)

    # Bottom subtitle bar
    draw.rectangle([0, H - 102, W, H], fill=(10, 16, 30))
    draw.rectangle([0, H - 104, W, H - 101], fill=BORDER)
    # Wrap subtitle cleanly up to 2 lines
    words = subtitle.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=FONT_SUB) <= W - 120:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    y0 = H - 86 if len(lines) == 2 else H - 68
    for i, ln in enumerate(lines[:2]):
        lw = draw.textlength(ln, font=FONT_SUB)
        draw.text(((W - lw) / 2, y0 + i * 36), ln, font=FONT_SUB, fill=(241, 245, 249))


def draw_terminal_window(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    title: str,
    lines: list[tuple[str, tuple[int, int, int]]],
    visible_count: int,
    font=FONT_MONO,
    line_h: int = 28,
) -> None:
    x1, y1, x2, y2 = box
    draw.rounded_rectangle([x1, y1, x2, y2], radius=14, fill=TERM_BG, outline=BORDER, width=2)
    draw.rounded_rectangle([x1, y1, x2, y1 + 42], radius=14, fill=TERM_HDR)
    draw.rectangle([x1, y1 + 28, x2, y1 + 42], fill=TERM_HDR)
    # Traffic light dots
    for idx, col in enumerate(((239, 68, 68), (245, 158, 11), (34, 197, 94))):
        cx = x1 + 24 + idx * 24
        draw.ellipse([cx - 7, y1 + 14, cx + 7, y1 + 28], fill=col)
    draw.text((x1 + 100, y1 + 9), title, font=FONT_SMALL, fill=SLATE_LT)

    y = y1 + 56
    for text, color in lines[:visible_count]:
        if y + line_h > y2 - 14:
            break
        draw.text((x1 + 22, y), text, font=font, fill=color)
        y += line_h


def paste_fit(canvas: Image.Image, img_path: Path, box: tuple[int, int, int, int]) -> None:
    x1, y1, x2, y2 = box
    bw, bh = x2 - x1, y2 - y1
    with Image.open(img_path) as im:
        im = im.convert("RGB")
        ratio = min(bw / im.width, bh / im.height)
        nw, nh = int(im.width * ratio), int(im.height * ratio)
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    px = x1 + (bw - nw) // 2
    py = y1 + (bh - nh) // 2
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([px - 6, py - 6, px + nw + 6, py + nh + 6], radius=10, fill=(255, 255, 255), outline=BORDER, width=2)
    canvas.paste(resized, (px, py))


def get_audio_duration(ffmpeg_exe: str, audio_path: Path) -> float:
    # Probe duration via ffmpeg stderr
    proc = subprocess.run(
        [ffmpeg_exe, "-i", str(audio_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )
    for line in proc.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 10.0


async def synth_all_audio(scripts: list[tuple[str, str]]) -> list[Path]:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    voices = [VOICE, VOICE, VOICE, "vi-VN-HoaiMyNeural"]
    for idx, (_, narration) in enumerate(scripts, start=1):
        mp3 = WORK_DIR / f"scene_{idx}.mp3"
        if mp3.exists() and mp3.stat().st_size > 5000:
            print(f"  [TTS] Reusing cached {mp3.name}")
            paths.append(mp3)
            continue
        last_err: Exception | None = None
        for attempt, voice_name in enumerate(voices, start=1):
            try:
                if attempt > 1:
                    await asyncio.sleep(1.5 * attempt)
                comm = edge_tts.Communicate(narration, voice_name, rate="+6%")
                await comm.save(str(mp3))
                if mp3.exists() and mp3.stat().st_size > 5000:
                    last_err = None
                    break
            except Exception as exc:
                last_err = exc
                print(f"  [TTS] Retry {attempt}/{len(voices)} for {mp3.name} ({exc.__class__.__name__})")
        if last_err is not None:
            raise last_err
        paths.append(mp3)
        print(f"  [TTS] Generated {mp3.name}")
        await asyncio.sleep(1.2)
    return paths


def render_scene_1_frame(progress: float, subtitle: str) -> Image.Image:
    im = Image.new("RGB", (W, H), NAVY_BG)
    draw = ImageDraw.Draw(im)
    draw_chrome(draw, 1, 5, "GIỚI THIỆU ĐỀ TÀI & KIẾN TRÚC HỆ THỐNG", subtitle)

    # Left intro card
    draw.rounded_rectangle([48, 112, 860, 940], radius=16, fill=(22, 33, 56), outline=BORDER, width=2)
    draw.rectangle([48, 112, 58, 940], fill=TEAL)
    draw.text((88, 140), "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN, ĐHQG-HCM", font=FONT_SMALL, fill=CYAN)
    draw.text((88, 174), "MÔN HỌC: NHẬP MÔN BẢO ĐẢM AN TOÀN THÔNG TIN (IE105)", font=FONT_SMALL, fill=SLATE_LT)

    draw.text((88, 236), "TRIỂN KHAI GIAO TIẾP AN TOÀN", font=FONT_HERO, fill=WHITE)
    draw.text((88, 290), "TRONG FLOWER (FL) BẰNG OPENSSL", font=FONT_HERO, fill=TEAL)

    draw.text((88, 360), "GVHD: PGS.TS. Nguyễn Tấn Cầm  •  NHÓM 10", font=FONT_H3, fill=AMBER)
    members = [
        "1. Ngô Gia Thịnh    —  MSSV: 24521687  (Trưởng nhóm)",
        "2. Võ Đình Tân      —  MSSV: 24521588  (Thành viên)",
        "3. Châu Phước Thọ   —  MSSV: 24521714  (Thành viên)",
        "4. Trần Minh Thuận  —  MSSV: 24521746  (Thành viên)",
    ]
    for idx, m in enumerate(members):
        y = 416 + idx * 54
        draw.rounded_rectangle([88, y, 820, y + 44], radius=8, fill=(15, 23, 42), outline=(45, 65, 95))
        draw.text((108, y + 9), m, font=FONT_BODY, fill=WHITE)

    draw.text((88, 684), "Nội dung kiểm chứng trong video Demo:", font=FONT_H3, fill=CYAN)
    checks = [
        "• Xây dựng PKI tự ký (Root CA RSA 4096 + Server SAN/EKU)",
        "• Kiểm chứng bắt tay TLS 1.3 bằng openssl s_client (Code 0)",
        "• Thử nghiệm 4 kịch bản tấn công âm tính (chặn 4/4)",
        "• So sánh bắt gói tin thật trên Wireshark 5.0.0 & Benchmark",
    ]
    for idx, c in enumerate(checks):
        draw.text((92, 728 + idx * 42), c, font=FONT_BODY, fill=SLATE_LT)

    # Right architecture figure
    paste_fit(im, FIG_DIR / "fig1_architecture.png", (895, 118, 1872, 936))
    return im


def render_scene_2_frame(progress: float, subtitle: str) -> Image.Image:
    im = Image.new("RGB", (W, H), NAVY_BG)
    draw = ImageDraw.Draw(im)
    draw_chrome(draw, 2, 5, "DEMO 1: SINH PKI OPENSSL 3.2.1 & BẮT TAY TLS 1.3", subtitle)

    term_lines = [
        ("PS D:\\IE105> powershell -ExecutionPolicy Bypass -File .\\scripts\\generate_certs.ps1", CYAN),
        ("Using OpenSSL: C:\\Program Files\\Git\\usr\\bin\\openssl.exe (OpenSSL 3.2.1 30 Jan 2024)", SLATE_DIM),
        ("[1/4] Generating Self-Signed Root CA (RSA 4096-bit, CA:TRUE, pathlen:0)...", WHITE),
        ("[2/4] Generating Flower Server Cert (RSA 2048-bit, SAN: localhost, 127.0.0.1)...", WHITE),
        ("      X509v3 Extended Key Usage: TLS Web Server Authentication (serverAuth)", GREEN),
        ("[3/4] Running openssl verify -CAfile certs/ca.crt certs/server.crt", CYAN),
        ("      D:\\IE105\\certs\\server.crt: OK", GREEN),
        ("      server.crt pubkey SHA256: aee753ff7b303c2b382011b4f9d80bcb261c9787b54eef9003d828cd9253d257", SLATE_LT),
        ("      server.key pubkey SHA256: aee753ff7b303c2b382011b4f9d80bcb261c9787b54eef9003d828cd9253d257  [MATCH]", GREEN),
        ("", WHITE),
        ("PS D:\\IE105> echo Q | openssl s_client -connect 127.0.0.1:8080 -servername localhost -CAfile certs/ca.crt", CYAN),
        ("depth=1 C=VN, ST=HCM, L=ThuDuc, O=UIT-IE105, OU=InfoSec, CN=Flower-Root-CA  [verify return:1]", GREEN),
        ("depth=0 C=VN, ST=HCM, L=ThuDuc, O=UIT-IE105, OU=FlowerServer, CN=localhost  [verify return:1]", GREEN),
        ("CONNECTED(00000004)", WHITE),
        ("No client certificate CA names sent   <-- Xác nhận 1-way Server-side TLS", AMBER),
        ("Peer signing digest: SHA256   |   Peer signature type: RSA-PSS", WHITE),
        ("Server Temp Key: X25519, 253 bits     <-- Perfect Forward Secrecy (PFS)", GREEN),
        ("SSL handshake has read 1753 bytes and written 381 bytes", SLATE_LT),
        ("New, TLSv1.3, Cipher is TLS_CHACHA20_POLY1305_SHA256", GREEN),
        ("Server public key is 2048 bit", SLATE_LT),
        ("Verify return code: 0 (ok)            <-- XÁC THỰC CHỨNG CHỈ THÀNH CÔNG 100%", GREEN),
    ]
    vis = max(2, int(progress * (len(term_lines) + 4)))
    draw_terminal_window(draw, (48, 108, 1340, 944), "Windows PowerShell — OpenSSL 3.2.1 PKI & TLS 1.3 Handshake Verification", term_lines, vis, font=FONT_MONO, line_h=35)

    # Right summary status panel
    draw.rounded_rectangle([1372, 108, 1872, 944], radius=14, fill=(22, 33, 56), outline=TEAL, width=2)
    draw.text((1404, 132), "KẾT QUẢ TEST 1 (ĐẠT)", font=FONT_H2, fill=GREEN)
    cards = [
        ("Giao thức đàm phán", "TLSv1.3 (RFC 8446)", GREEN),
        ("Cipher Suite AEAD", "TLS_CHACHA20_POLY1305_SHA256", CYAN),
        ("Trao đổi khóa (PFS)", "X25519 (253 bits)", TEAL),
        ("Chữ ký số Server", "RSA-PSS (SHA-256)", WHITE),
        ("Chuỗi tin cậy PKI", "Verify return code: 0 (ok)", GREEN),
        ("Chế độ xác thực", "Server-side TLS (1-way)", AMBER),
    ]
    for i, (k, v, col) in enumerate(cards):
        y = 198 + i * 116
        draw.rounded_rectangle([1400, y, 1844, y + 96], radius=10, fill=(15, 23, 42), outline=BORDER)
        draw.text((1420, y + 14), k, font=FONT_SMALL, fill=SLATE_DIM)
        draw.text((1420, y + 48), v, font=FONT_H3, fill=col)

    return im


def render_scene_3_frame(progress: float, subtitle: str) -> Image.Image:
    im = Image.new("RGB", (W, H), NAVY_BG)
    draw = ImageDraw.Draw(im)
    draw_chrome(draw, 3, 5, "DEMO 2: 4 KỊCH BẢN KIỂM THỬ ÂM TÍNH (CHỐNG GIẢ MẠO & HẠ CẤP)", subtitle)

    tests = [
        (
            "TEST 2a: Sai CA tin cậy (fake_ca.crt) — Chống MITM",
            [
                ("$ python -m src.client --tls --ca-cert certs/fake_ca.crt", CYAN),
                ("Flower FL Client #0 | TLS: ENABLED | CA: certs/fake_ca.crt", SLATE_LT),
                ("[Client 0] CONNECTION REJECTED (gRPC/TLS Error)", RED),
                ("StatusCode.UNAVAILABLE: Tls handshake failed (TSI_PROTOCOL_FAILURE)", RED),
                ("SSL_ERROR_SSL: CERTIFICATE_VERIFY_FAILED: unable to get local issuer", AMBER),
                ("Client Exit Code: 1  ==>  [PASS: ĐÃ CHẶN CA GIẢ MẠO]", GREEN),
            ],
        ),
        (
            "TEST 2b: Không cung cấp Root CA (System Store)",
            [
                ("$ python -m src.client --tls --ca-cert none", CYAN),
                ("Flower FL Client #0 | TLS: ENABLED | CA: OS Trust Store", SLATE_LT),
                ("[Client 0] CONNECTION REJECTED (gRPC/TLS Error)", RED),
                ("StatusCode.UNAVAILABLE: Tls handshake failed (TSI_PROTOCOL_FAILURE)", RED),
                ("SSL_ERROR_SSL: CERTIFICATE_VERIFY_FAILED: unable to get local issuer", AMBER),
                ("Client Exit Code: 1  ==>  [PASS: TỪ CHỐI SELF-SIGNED CA]", GREEN),
            ],
        ),
        (
            "TEST 2c: Chứng chỉ sai SAN (wrong-domain.local)",
            [
                ("$ python -m src.server --tls --cert certs/server_bad_san.crt", CYAN),
                ("$ python -m src.client --tls --ca-cert certs/ca.crt --server 127.0.0.1:8080", CYAN),
                ("[Client 0] CONNECTION REJECTED (gRPC/TLS Error)", RED),
                ("StatusCode.UNAVAILABLE: Custom verification check failed:", RED),
                ("UNAUTHENTICATED: Hostname Verification Check failed.", AMBER),
                ("Client Exit Code: 1  ==>  [PASS: CHỐNG MẠO DANH HOSTNAME]", GREEN),
            ],
        ),
        (
            "TEST 2d: Client Plaintext -> Server TLS (Chống hạ cấp)",
            [
                ("$ python -m src.server --tls  (yêu cầu TLS 1.3)", CYAN),
                ("$ python -m src.client --server 127.0.0.1:8080  (insecure=True)", CYAN),
                ("[Client 0] CONNECTION REJECTED (gRPC/TLS Error)", RED),
                ("StatusCode.UNAVAILABLE: failed to connect to all addresses", RED),
                ("ipv4:127.0.0.1:8080: End of TCP stream", AMBER),
                ("Client Exit Code: 1  ==>  [PASS: TỪ CHỐI KẾT NỐI PLAINTEXT]", GREEN),
            ],
        ),
    ]
    positions = [
        (48, 106, 944, 514),
        (976, 106, 1872, 514),
        (48, 538, 944, 946),
        (976, 538, 1872, 946),
    ]
    for idx, ((title, lines), box) in enumerate(zip(tests, positions)):
        # Reveal panels sequentially across the scene
        panel_start = idx * 0.21
        panel_prog = max(0.0, min(1.0, (progress - panel_start) / 0.24))
        vis = int(panel_prog * (len(lines) + 1))
        draw_terminal_window(draw, box, title, lines, vis, font=FONT_MONOS, line_h=44)
    return im


def render_scene_4_frame(progress: float, subtitle: str) -> Image.Image:
    im = Image.new("RGB", (W, H), NAVY_BG)
    draw = ImageDraw.Draw(im)
    draw_chrome(draw, 4, 5, "DEMO 3: PHÂN TÍCH GÓI TIN WIRESHARK / TSHARK 5.0.0 (NO-TLS vs TLS 1.3)", subtitle)

    # Top panel: No-TLS leaked
    no_tls_lines = [
        ("$ tshark -r evidence/no_tls_capture.pcapng -d tcp.port==8080,http2 -Y 'frame contains \"CLIENT_0_SECRET_METRICS_DEMO\"'", CYAN),
        ("Capture: 22,476 bytes (\\Device\\NPF_Loopback, port 8080)  |  KẾT QUẢ LỌC: 6 GÓI TIN BỊ LỘ BẢN RÕ!", RED),
        ("  #47  127.0.0.1 -> 127.0.0.1  HTTP2     273  HEADERS[1]: POST /flwr.proto.FlowerService/Join", SLATE_LT),
        ("  #71  127.0.0.1 -> 127.0.0.1  GRPC/PB   549  DATA[1] (GRPC) (PROTOBUF)  [fit() round 1]", AMBER),
        ("  #81  127.0.0.1 -> 127.0.0.1  GRPC/PB   173  DATA[1] (GRPC) (PROTOBUF)  [evaluate() round 1]", RED),
        ("Hex + ASCII Dump (Packet #81 — LỘ NGUYÊN VĂN METRICS):", AMBER),
        ("  0050  63 65 73 73 15 34 56 65 3e 1a 22 2c 0a 0a 63   cess.4Ve>.,..c", WHITE),
        ("  0060  6c 69 65 6e 74 5f 74 61 67 12 24 12 1c 43 4c 49   lient_tag.$..CLI   <-- LỘ TÊN TRƯỜNG!", RED),
        ("  0070  45 4e 54 5f 30 5f 53 45 43 52 45 54 5f 4d 45 54   ENT_0_SECRET_MET   <-- LỘ GIÁ TRỊ BẢN RÕ!", RED),
        ("  0080  52 49 43 53 5f 44 45 4d 4f 0a 08 61 63 63 75 72   RICS_DEMO..accur   <-- LỘ ACCURACY 0.9333!", RED),
    ]
    vis1 = max(2, int(min(1.0, progress / 0.48) * (len(no_tls_lines) + 1)))
    draw_terminal_window(
        draw, (48, 104, 1872, 506),
        "Wireshark / TShark 5.0.0 — CHẾ ĐỘ NO-TLS (evidence/no_tls_capture.pcapng) — CẢNH BÁO LỘ DỮ LIỆU",
        no_tls_lines, vis1, font=FONT_MONOS, line_h=33,
    )

    # Bottom panel: TLS 1.3 encrypted
    tls_lines = [
        ("$ tshark -r evidence/tls_capture.pcapng -d tcp.port==8080,tls -Y 'frame contains \"CLIENT_0_SECRET_METRICS_DEMO\"'", CYAN),
        ("Capture: 34,484 bytes (\\Device\\NPF_Loopback, port 8080)  |  KẾT QUẢ LỌC: 0 GÓI TIN (MÃ HÓA 100%!)", GREEN),
        ("  #33  127.0.0.1 -> 127.0.0.1  TLSv1.2  1489  Client Hello (negotiating TLS 1.3 + X25519)", SLATE_LT),
        ("  #35  127.0.0.1 -> 127.0.0.1  TLSv1.3  2890  Server Hello, Change Cipher Spec, Application Data [Cert Đã Mã Hóa]", GREEN),
        ("  #37  127.0.0.1 -> 127.0.0.1  TLSv1.3   108  Change Cipher Spec, Application Data [Client Finished]", GREEN),
        ("  #98  127.0.0.1 -> 127.0.0.1  TLSv1.3   195  Application Data  [evaluate() đã mã hóa ChaCha20-Poly1305]", TEAL),
        ("Hex + ASCII Dump (Packet #98 — CHỈ THẤY HEADER TLS 17 03 03 + BẢN MÃ NGẪU NHIÊN):", TEAL),
        ("  0020  a9 27 f9 49 50 18 00 ee 35 5a 00 00 17 03 03 00   .'.IP...5Z......   <-- TLS Record Header", WHITE),
        ("  0030  92 9c 3c 60 c1 3f 6c ae a2 23 d4 b8 f3 68 b1 27   ..<`.?l..#...h.'   <-- CIPHERTEXT!", GREEN),
        ("  0040  fd 43 be 9d 53 77 1b d5 e3 44 af d4 40 a3 e8 7d   .C..Sw...D..@..}   <-- KHÔNG THỂ ĐỌC LÉN!", GREEN),
    ]
    p2 = max(0.0, (progress - 0.42) / 0.48)
    vis2 = int(min(1.0, p2) * (len(tls_lines) + 1))
    draw_terminal_window(
        draw, (48, 528, 1872, 946),
        "Wireshark / TShark 5.0.0 — CHẾ ĐỘ TLS 1.3 (evidence/tls_capture.pcapng) — AN TOÀN TUYỆT ĐỐI",
        tls_lines, vis2, font=FONT_MONOS, line_h=33,
    )
    return im


def render_scene_5_frame(progress: float, subtitle: str) -> Image.Image:
    im = Image.new("RGB", (W, H), NAVY_BG)
    draw = ImageDraw.Draw(im)
    draw_chrome(draw, 5, 5, "DEMO 4: BENCHMARK HIỆU NĂNG & TỔNG KẾT NHÓM 10", subtitle)

    paste_fit(im, FIG_DIR / "fig6_benchmark_chart.png", (48, 108, 1280, 680))

    # Right conclusion panel
    draw.rounded_rectangle([1312, 108, 1872, 680], radius=14, fill=(22, 33, 56), outline=TEAL, width=2)
    draw.text((1344, 134), "TỔNG KẾT KẾT QUẢ", font=FONT_H2, fill=TEAL)
    items = [
        ("Độ chính xác mô hình", "93.33% (Log Loss = 0.2239)\nĐồng nhất giữa No-TLS & TLS 1.3", GREEN),
        ("Thời gian trung bình", "No-TLS: 4.0474s | TLS: 3.9573s\nOverhead gần như bằng 0", CYAN),
        ("Mức độ an toàn", "PKI Verify OK • Chặn 4/4 test âm tính\n0 gói plaintext trên Wireshark", AMBER),
        ("Thành viên Nhóm 10", "Ngô Gia Thịnh (TN) • Võ Đình Tân\nChâu Phước Thọ • Trần Minh Thuận", WHITE),
    ]
    for i, (k, v, col) in enumerate(items):
        y = 194 + i * 116
        draw.rounded_rectangle([1338, y, 1844, y + 100], radius=10, fill=(15, 23, 42), outline=BORDER)
        draw.text((1358, y + 10), k, font=FONT_SMALL, fill=SLATE_DIM)
        draw.text((1358, y + 40), v, font=FONT_BODY, fill=col)

    # Closing banner
    draw.rounded_rectangle([48, 710, 1872, 944], radius=16, fill=NAVY_BAR, outline=TEAL, width=2)
    msg1 = "CẢM ƠN THẦY VÀ CÁC BẠN ĐÃ THEO DÕI DEMO CỦA NHÓM 10!"
    w1 = draw.textlength(msg1, font=FONT_TITLE)
    draw.text(((W - w1) / 2, 744), msg1, font=FONT_TITLE, fill=WHITE)
    msg2 = "Đề tài: Triển khai giao tiếp an toàn trong Flower (Federated Learning) bằng OpenSSL  •  Môn: Nhập môn bảo đảm An Toàn Thông Tin (IE105)"
    w2 = draw.textlength(msg2, font=FONT_H3)
    draw.text(((W - w2) / 2, 824), msg2, font=FONT_H3, fill=CYAN)
    msg3 = "Toàn bộ mã nguồn, bộ chứng chỉ OpenSSL, log kiểm thử và 2 tệp .pcapng Wireshark gốc đều có trong gói nộp bài."
    w3 = draw.textlength(msg3, font=FONT_BODY)
    draw.text(((W - w3) / 2, 874), msg3, font=FONT_BODY, fill=SLATE_LT)
    return im


def main() -> None:
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    print(f"Using FFmpeg: {ffmpeg_exe}")

    scenes = [
        (
            render_scene_1_frame,
            "Xin chào thầy và các bạn. Đây là video demo thực nghiệm của Nhóm 10, môn Nhập môn bảo đảm An Toàn Thông Tin, "
            "với đề tài Triển khai giao tiếp an toàn trong Flower bằng OpenSSL. "
            "Hệ thống gồm hai tầng: tầng PKI tự ký dùng OpenSSL 3.2.1 và tầng huấn luyện Học liên kết Flower qua kênh gRPC được bọc bởi TLS 1.3.",
            "Nhóm 10 (Ngô Gia Thịnh - TN, Võ Đình Tân, Châu Phước Thọ, Trần Minh Thuận) — GVHD: PGS.TS. Nguyễn Tấn Cầm.",
        ),
        (
            render_scene_2_frame,
            "Đầu tiên, nhóm chạy script sinh hạ tầng PKI gồm Root CA khóa RSA 4096 bit và chứng chỉ Server X.509 phiên bản 3 có đầy đủ SAN và EKU serverAuth. "
            "Lệnh openssl verify trả về OK và hàm băm khóa công khai khớp tuyệt đối. "
            "Khi kiểm tra trực tiếp Flower Server bằng openssl s_client, kết nối đàm phán thành công TLS 1.3, bộ mã ChaCha20-Poly1305, khóa tạm X25519 và mã xác minh bằng 0.",
            "Demo 1: OpenSSL 3.2.1 verify OK & bắt tay TLS 1.3 (TLS_CHACHA20_POLY1305_SHA256, X25519, Verify return code: 0).",
        ),
        (
            render_scene_3_frame,
            "Tiếp theo là 4 kịch bản kiểm thử âm tính để chứng minh khả năng phòng vệ. "
            "Test 2a dùng CA giả mạo và Test 2b không cung cấp Root CA tự ký đều bị từ chối với lỗi certificate verify failed. "
            "Test 2c dùng chứng chỉ sai SAN bị chặn bởi kiểm tra Hostname. "
            "Và Test 2d khi Client cố tình kết nối không mã hóa vào Server TLS cũng bị ngắt kết nối ngay lập tức.",
            "Demo 2: Chặn đứng 4/4 kịch bản kiểm thử âm tính (Fake CA, System Store, Sai SAN, Hạ cấp Plaintext — đều Exit Code = 1).",
        ),
        (
            render_scene_4_frame,
            "Đây là bằng chứng bắt gói tin trực tiếp trên Npcap Loopback bằng Wireshark và TShark 5.0.0 ở cổng 8080. "
            "Ở khung trên, khi tắt TLS, bộ lọc tìm thấy 6 gói tin lộ rõ chuỗi nhạy cảm client 0 secret metrics demo cùng chỉ số accuracy trong gói số 81. "
            "Ngược lại ở khung dưới, khi bật TLS 1.3, toàn bộ dữ liệu đều là TLS Application Data, bộ lọc trả về 0 gói tin và gói số 98 chỉ còn bản mã ngẫu nhiên không thể đọc lén.",
            "Demo 3: Wireshark 5.0.0 — No-TLS lộ 6 gói văn bản thuần (#81) so với TLS 1.3 mã hóa hoàn toàn 100% (0 gói bị lộ).",
        ),
        (
            render_scene_5_frame,
            "Cuối cùng là kết quả đo hiệu năng qua 3 lượt chạy độc lập, mỗi lượt 5 vòng huấn luyện trên tập dữ liệu Iris. "
            "Độ chính xác mô hình giữ nguyên tuyệt đối 93.33 phần trăm ở cả hai chế độ, và thời gian trung bình giữa TLS 1.3 và không mã hóa gần như tương đương nhau. "
            "Cảm ơn thầy và các bạn đã theo dõi phần demo của Nhóm 10.",
            "Demo 4: Độ chính xác giữ nguyên 93.33%, overhead hiệu năng TLS 1.3 không đáng kể — Cảm ơn thầy và các bạn đã theo dõi!",
        ),
    ]

    print("1. Synthesizing Vietnamese neural voiceover...")
    audio_paths = asyncio.run(synth_all_audio([(s[2], s[1]) for s in scenes]))

    # Render each scene video segment with synced audio
    seg_paths: list[Path] = []
    for idx, ((render_fn, _, subtitle), audio_p) in enumerate(zip(scenes, audio_paths), start=1):
        dur = get_audio_duration(ffmpeg_exe, audio_p) + 1.2
        total_frames = int(round(dur * FPS))
        seg_mp4 = WORK_DIR / f"seg_{idx}.mp4"
        print(f"2. Rendering Scene {idx}/5 ({dur:.1f}s, {total_frames} frames)...")

        cmd = [
            ffmpeg_exe, "-y",
            "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
            "-i", "-",
            "-i", str(audio_p),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k",
            "-af", "adelay=400|400,apad",
            "-t", f"{dur:.2f}",
            str(seg_mp4),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        assert proc.stdin is not None
        # Render keyframe changes efficiently (step every 4 frames = 6 updates/sec, smooth & fast!)
        last_bytes = b""
        for f in range(total_frames):
            if f % 4 == 0 or f == total_frames - 1:
                prog = f / max(1, total_frames - 1)
                frame = render_fn(prog, subtitle)
                last_bytes = frame.tobytes()
            proc.stdin.write(last_bytes)
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg failed on scene {idx} with exit code {rc}")
        seg_paths.append(seg_mp4)

    # Concatenate all segments seamlessly
    concat_txt = WORK_DIR / "concat.txt"
    concat_txt.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in seg_paths),
        encoding="utf-8",
    )
    print("3. Concatenating final 1080p MP4...")
    subprocess.run(
        [
            ffmpeg_exe, "-y", "-f", "concat", "-safe", "0",
            "-i", str(concat_txt),
            "-c", "copy",
            "-movflags", "+faststart",
            str(OUTPUT_MP4),
        ],
        check=True,
        stderr=subprocess.DEVNULL,
    )
    total_dur = get_audio_duration(ffmpeg_exe, OUTPUT_MP4)
    print(f"[OK] Demo video ready: {OUTPUT_MP4} ({OUTPUT_MP4.stat().st_size:,} bytes, {total_dur:.1f}s)")


if __name__ == "__main__":
    main()
