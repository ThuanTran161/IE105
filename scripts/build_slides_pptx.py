"""Build a harmonious, readable 16:9 PowerPoint deck with full Presenter Notes for IE105 Group 10."""

from __future__ import annotations

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = PROJECT_ROOT / "evidence" / "figures"
OUTPUT_PPTX = PROJECT_ROOT / "Slide_Bao_Cao_IE105_Flower_OpenSSL_TLS.pptx"

# Harmonious Academic Light Palette (UIT InfoSec)
BG_CANVAS   = RGBColor(0xF8, 0xFA, 0xFC)  # Soft warm off-white
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
NAVY_DEEP   = RGBColor(0x16, 0x2B, 0x4D)  # Primary UIT Navy
NAVY_MID    = RGBColor(0x1E, 0x40, 0x79)
BLUE_ACCENT = RGBColor(0x2B, 0x6C, 0xB0)  # Calm Royal Blue
TEAL        = RGBColor(0x0D, 0x94, 0x88)  # Harmonious Emerald-Teal
TEAL_LIGHT  = RGBColor(0xF0, 0xFD, 0xFA)
BLUE_LIGHT  = RGBColor(0xEF, 0xF6, 0xFF)
AMBER       = RGBColor(0xB4, 0x53, 0x09)
AMBER_LIGHT = RGBColor(0xFF, 0xFB, 0xEB)
RED_SOFT    = RGBColor(0xB9, 0x1C, 0x1C)
RED_LIGHT   = RGBColor(0xFE, 0xF2, 0xF2)
TEXT_MAIN   = RGBColor(0x1E, 0x29, 0x3B)  # Rich slate charcoal
TEXT_SUB    = RGBColor(0x47, 0x55, 0x69)
TEXT_MUTED  = RGBColor(0x64, 0x74, 0x8B)
BORDER_SOFT = RGBColor(0xCB, 0xD5, 0xE1)
CYAN_SOFT   = RGBColor(0x7D, 0xD3, 0xFC)
MINT_SOFT   = RGBColor(0x99, 0xF6, 0xE4)

FONT_MAIN = "Segoe UI"
TOTAL_SLIDES = 12
COURSE_NAME = "Nhập môn bảo đảm An Toàn Thông Tin (IE105)"


def new_slide(prs: Presentation, bg_color=BG_CANVAS):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = bg_color
    return slide


def set_notes(slide, text: str) -> None:
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text.strip()


def add_rect(slide, left, top, width, height, fill_color, line_color=None, line_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if line_color is not None:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_pt)
    else:
        shp.line.fill.background()
    if rounded and hasattr(shp, "adjustments") and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.06
    return shp


def add_textbox(
    slide,
    left,
    top,
    width,
    height,
    text,
    font_size=15,
    bold=False,
    color=TEXT_MAIN,
    align=PP_ALIGN.LEFT,
    font_name=FONT_MAIN,
    line_spacing=1.2,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = line
        r.font.name = font_name
        r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def add_bullets(
    slide,
    left,
    top,
    width,
    height,
    items: list[tuple[str, str]],
    font_size=15,
    space_after=9,
    bullet_color=TEAL,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.22
        r0 = p.add_run()
        r0.text = "▪  "
        r0.font.name = FONT_MAIN
        r0.font.size = Pt(font_size)
        r0.font.bold = True
        r0.font.color.rgb = bullet_color
        if lead:
            r1 = p.add_run()
            r1.text = lead
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = NAVY_DEEP
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT_MAIN
        r2.font.size = Pt(font_size)
        r2.font.color.rgb = TEXT_MAIN
    return tb


def add_card(slide, left, top, width, height, title, accent_color=BLUE_ACCENT, bg_color=WHITE):
    add_rect(slide, left, top, width, height, bg_color, line_color=BORDER_SOFT, line_pt=1.0, rounded=True)
    # Clean top accent bar inside card
    add_rect(slide, left + 0.14, top + 0.08, width - 0.28, 0.055, accent_color)
    if title:
        add_textbox(
            slide,
            left + 0.22,
            top + 0.19,
            width - 0.44,
            0.42,
            title,
            font_size=16,
            bold=True,
            color=accent_color,
        )


def add_header_footer(slide, section_tag: str, title: str, subtitle: str, slide_num: int):
    # Clean light header with refined Navy accent bar on left + subtle bottom hairline
    add_rect(slide, 0, 0, 13.333, 1.15, WHITE)
    add_rect(slide, 0, 0, 0.18, 1.15, NAVY_DEEP)
    add_rect(slide, 0, 1.14, 13.333, 0.025, BORDER_SOFT)

    # Pill tag on top-right
    add_rect(slide, 10.65, 0.22, 2.25, 0.34, BLUE_LIGHT, line_color=BORDER_SOFT, line_pt=0.8, rounded=True)
    add_textbox(
        slide,
        10.65,
        0.24,
        2.25,
        0.30,
        section_tag,
        font_size=10.5,
        bold=True,
        color=BLUE_ACCENT,
        align=PP_ALIGN.CENTER,
    )

    add_textbox(slide, 0.50, 0.15, 10.0, 0.50, title, font_size=23, bold=True, color=NAVY_DEEP)
    add_textbox(slide, 0.50, 0.67, 11.8, 0.38, subtitle, font_size=13, color=TEXT_SUB)

    # Subtle bottom footer
    add_rect(slide, 0, 7.12, 13.333, 0.38, WHITE)
    add_rect(slide, 0, 7.11, 13.333, 0.015, BORDER_SOFT)
    add_textbox(
        slide,
        0.50,
        7.15,
        10.2,
        0.28,
        f"Nhóm 10  •  {COURSE_NAME}  •  Flower (Federated Learning) & OpenSSL TLS 1.3",
        font_size=10.5,
        color=TEXT_MUTED,
    )
    add_textbox(
        slide,
        11.6,
        7.15,
        1.25,
        0.28,
        f"Trang {slide_num} / {TOTAL_SLIDES}",
        font_size=10.5,
        bold=True,
        color=NAVY_DEEP,
        align=PP_ALIGN.RIGHT,
    )


def add_picture_fit(slide, img_path: Path, box_left, box_top, box_w, box_h):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(box_w / iw, box_h / ih)
    w = iw * ratio
    h = ih * ratio
    left = box_left + (box_w - w) / 2
    top = box_top + (box_h - h) / 2
    # Subtle frame behind picture
    add_rect(slide, left - 0.05, top - 0.05, w + 0.10, h + 0.10, WHITE, line_color=BORDER_SOFT, line_pt=1.0)
    slide.shapes.add_picture(str(img_path), Inches(left), Inches(top), width=Inches(w), height=Inches(h))


def build_slides() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # =========================================================================
    # SLIDE 1: Harmonious Academic Cover Slide
    # =========================================================================
    s1 = new_slide(prs, bg_color=NAVY_DEEP)
    # Soft architectural right accent panel
    add_rect(s1, 0, 0, 0.30, 7.5, TEAL)
    add_rect(s1, 8.95, 0, 4.383, 7.5, WHITE)
    add_rect(s1, 8.95, 0, 0.07, 7.5, TEAL)

    # Left side: University + Topic
    add_textbox(
        s1, 0.78, 0.55, 7.8, 0.42,
        "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN, ĐHQG-HCM",
        font_size=14.5, bold=True, color=CYAN_SOFT,
    )
    add_textbox(
        s1, 0.78, 0.95, 7.8, 0.38,
        "KHOA KHOA HỌC VÀ KỸ THUẬT THÔNG TIN",
        font_size=12.5, color=RGBColor(0xCB, 0xD5, 0xE1),
    )
    add_rect(s1, 0.78, 1.48, 2.4, 0.05, TEAL)

    add_textbox(
        s1, 0.78, 1.80, 7.8, 0.42,
        "BÁO CÁO ĐỒ ÁN MÔN HỌC",
        font_size=14, bold=True, color=MINT_SOFT,
    )
    add_textbox(
        s1, 0.78, 2.28, 7.8, 2.05,
        "TRIỂN KHAI GIAO TIẾP AN TOÀN\nTRONG FLOWER\n(FEDERATED LEARNING)\nBẰNG OPENSSL",
        font_size=31, bold=True, color=WHITE, line_spacing=1.18,
    )
    add_textbox(
        s1, 0.78, 4.75, 7.7, 0.95,
        "Xây dựng PKI tự ký (X.509v3), tích hợp TLS 1.3 vào gRPC/Flower\nvà kiểm chứng thực nghiệm trực tiếp trên Wireshark 5.0.0",
        font_size=14.5, color=RGBColor(0xE2, 0xE8, 0xF0), line_spacing=1.3,
    )
    add_rect(s1, 0.78, 6.08, 7.55, 0.78, NAVY_MID, line_color=BLUE_ACCENT, line_pt=1.0, rounded=True)
    add_textbox(
        s1, 0.98, 6.20, 7.2, 0.55,
        "Môn học: Nhập môn bảo đảm An Toàn Thông Tin (IE105)\nCông nghệ: Python 3.14 • Flower 1.46 • OpenSSL 3.2.1 • TLS 1.3 • Wireshark 5.0.0",
        font_size=12.5, color=WHITE, line_spacing=1.25,
    )

    # Right side: Group 10 Members Card
    add_textbox(
        s1, 9.38, 0.75, 3.6, 0.48,
        "NHÓM THỰC HIỆN: NHÓM 10",
        font_size=17, bold=True, color=NAVY_DEEP,
    )
    add_rect(s1, 9.38, 1.25, 3.45, 0.04, TEAL)

    members = [
        ("1. Ngô Gia Thịnh", "MSSV: 24521687  •  Trưởng nhóm"),
        ("2. Võ Đình Tân", "MSSV: 24521588  •  Thành viên"),
        ("3. Châu Phước Thọ", "MSSV: 24521714  •  Thành viên"),
        ("4. Trần Minh Thuận", "MSSV: 24521746  •  Thành viên"),
    ]
    for idx, (m_name, m_info) in enumerate(members):
        y = 1.55 + idx * 1.05
        add_rect(s1, 9.35, y, 3.55, 0.88, BG_CANVAS, line_color=BORDER_SOFT, line_pt=0.9, rounded=True)
        add_rect(s1, 9.35, y + 0.14, 0.08, 0.60, TEAL if idx == 0 else BLUE_ACCENT)
        add_textbox(s1, 9.56, y + 0.10, 3.25, 0.36, m_name, font_size=14.5, bold=True, color=NAVY_DEEP)
        add_textbox(s1, 9.56, y + 0.46, 3.25, 0.32, m_info, font_size=12, color=TEXT_SUB)

    add_rect(s1, 9.35, 5.95, 3.55, 0.92, BLUE_LIGHT, line_color=BORDER_SOFT, line_pt=0.9, rounded=True)
    add_textbox(
        s1, 9.52, 6.06, 3.25, 0.72,
        "GVHD: PGS.TS. Nguyễn Tấn Cầm\nHọc kỳ 1 • Năm học 2026 - 2027",
        font_size=11.8, bold=True, color=NAVY_DEEP, line_spacing=1.35,
    )
    set_notes(
        s1,
        """[PHÂN CÔNG & THỜI LƯỢNG] Ngô Gia Thịnh (Trưởng nhóm) — ~35 giây (phụ trách Slide 1–6; 2 người thuyết trình: Thịnh S1–S6, Tân S7–S12).

[LỜI THUYẾT TRÌNH GỢI Ý]
"Kính chào PGS.TS. Nguyễn Tấn Cầm và các bạn. Em là Ngô Gia Thịnh, đại diện Nhóm 10 (gồm 4 thành viên: Ngô Gia Thịnh, Võ Đình Tân, Châu Phước Thọ và Trần Minh Thuận). Hôm nay em cùng bạn Võ Đình Tân xin phép thay mặt nhóm trình bày đồ án môn Nhập môn bảo đảm An Toàn Thông Tin (IE105) với đề tài: 'Triển khai giao tiếp an toàn trong Flower (Federated Learning) bằng OpenSSL'.
Trong bài báo cáo này, nhóm tập trung xây dựng một hạ tầng PKI tự ký chuẩn X.509v3 bằng OpenSSL 3.2.1, tích hợp giao thức TLS 1.3 vào kênh truyền gRPC của Flower và kiểm chứng thực nghiệm đầy đủ bằng Wireshark 5.0.0."

[LƯU Ý] Giữ tốc độ nói vừa phải, tự tin, chào thầy Nguyễn Tấn Cầm và giới thiệu rõ 2 bạn thuyết trình chính (Thịnh & Tân) cùng đủ 4 thành viên Nhóm 10.""",
    )

    # =========================================================================
    # SLIDE 2: Agenda
    # =========================================================================
    s2 = new_slide(prs)
    add_header_footer(
        s2, "LỘ TRÌNH", "NỘI DUNG TRÌNH BÀY",
        "Tổng quan 5 phần chính của đồ án môn Nhập môn bảo đảm An Toàn Thông Tin", 2,
    )

    agenda = [
        ("01", "Đặt vấn đề & Mô hình mối đe dọa", "Rủi ro kênh truyền plaintext mặc định trong Flower và 3 mục tiêu bảo mật cốt lõi.", BLUE_ACCENT),
        ("02", "Cơ sở lý thuyết PKI, X.509v3 & TLS 1.3", "Root CA, thuộc tính SAN/EKU, bắt tay TLS 1.3 (1-RTT, X25519, AEAD) và OpenSSL.", TEAL),
        ("03", "Thiết kế kiến trúc & Triển khai hệ thống", "Kiến trúc 2 tầng (PKI + Flower FL), tự động sinh chứng chỉ và tích hợp code Server/Client.", NAVY_MID),
        ("04", "Thực nghiệm kiểm thử & Đánh giá kết quả", "Kiểm chứng openssl s_client, 4 ca kiểm thử âm tính, bắt gói Wireshark 5.0.0 & Benchmark.", AMBER),
        ("05", "Kết luận & Hướng phát triển", "Tổng kết kết quả đạt được, phân tích hạn chế 1-way TLS và hướng mở rộng lên mTLS / DP.", NAVY_DEEP),
    ]
    for idx, (num, heading, desc, col) in enumerate(agenda):
        y = 1.48 + idx * 1.07
        add_rect(s2, 0.75, y, 0.95, 0.86, col, rounded=True)
        add_textbox(s2, 0.75, y + 0.17, 0.95, 0.52, num, font_size=22, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_rect(s2, 1.88, y, 10.7, 0.86, WHITE, line_color=BORDER_SOFT, line_pt=1.0, rounded=True)
        add_textbox(s2, 2.15, y + 0.10, 10.2, 0.36, heading, font_size=16.5, bold=True, color=NAVY_DEEP)
        add_textbox(s2, 2.15, y + 0.46, 10.2, 0.34, desc, font_size=13.5, color=TEXT_SUB)

    set_notes(
        s2,
        """[PHÂN CÔNG & THỜI LƯỢNG] Ngô Gia Thịnh (Trưởng nhóm) — ~25 giây.

[LỜI THUYẾT TRÌNH GỢI Ý]
"Bài trình bày của nhóm gồm 5 phần chính:
- Phần 1: Đặt vấn đề và phân tích mô hình mối đe dọa trong Học liên kết.
- Phần 2: Cơ sở lý thuyết về hạ tầng khóa công khai PKI, chứng chỉ X.509v3 và TLS 1.3.
- Phần 3: Thiết kế kiến trúc 2 tầng và quy trình triển khai bằng OpenSSL 3.2.1 cùng Flower.
- Phần 4: Kết quả thực nghiệm kiểm thử bảo mật, phân tích gói tin thật trên Wireshark 5.0.0 và đánh giá hiệu năng.
- Phần 5: Kết luận, các hạn chế hiện tại và hướng phát triển tiếp theo." """,
    )

    # =========================================================================
    # SLIDE 3: Problem Statement & Threat Model
    # =========================================================================
    s3 = new_slide(prs)
    add_header_footer(
        s3, "PHẦN 01", "1. ĐẶT VẤN ĐỀ & MÔ HÌNH MỐI ĐE DỌA (THREAT MODEL)",
        "Vì sao kênh truyền mặc định của Flower dễ tổn thương và mục tiêu bảo vệ của đồ án", 3,
    )

    add_card(s3, 0.55, 1.45, 5.95, 4.35, "Rủi ro khi giao tiếp Plaintext (No-TLS)", accent_color=RED_SOFT, bg_color=WHITE)
    add_bullets(
        s3, 0.80, 2.15, 5.45, 3.5,
        [
            ("Dữ liệu FL vẫn đi qua mạng: ", "Dù dữ liệu thô ở lại Client, trọng số mô hình (weights) và metrics vẫn truyền liên tục qua gRPC/HTTP2."),
            ("Nghe lén (Passive Sniffing): ", "Kẻ tấn công dùng Wireshark đọc nguyên văn bản rõ metadata, chỉ số accuracy và tham số mô hình."),
            ("Xen giữa (Active MITM): ", "Có thể sửa gói tin giữa đường để tiêm trọng số độc hại làm hỏng mô hình toàn cục."),
            ("Giả mạo máy chủ (Rogue Server): ", "Client kết nối nhầm Server giả nếu không có cơ chế xác thực chứng chỉ số."),
        ],
        font_size=14.5, space_after=10, bullet_color=RED_SOFT,
    )

    add_card(s3, 6.80, 1.45, 5.98, 4.35, "Mục tiêu bảo mật (Server-side TLS 1.3)", accent_color=TEAL, bg_color=WHITE)
    add_bullets(
        s3, 7.05, 2.15, 5.48, 3.5,
        [
            ("Confidentiality (Tính bí mật): ", "Mã hóa toàn bộ kênh gRPC bằng AEAD TLS_CHACHA20_POLY1305_SHA256."),
            ("Integrity (Tính toàn vẹn): ", "Thẻ xác thực Poly1305 phát hiện và hủy bỏ tức thì mọi gói tin bị chỉnh sửa."),
            ("Server Authentication (Xác thực): ", "Client xác minh chuỗi Root CA, SAN (localhost / 127.0.0.1) và EKU=serverAuth."),
            ("Chống hạ cấp giao thức: ", "Flower Server TLS từ chối hoàn toàn kết nối Plaintext (insecure=True)."),
        ],
        font_size=14.5, space_after=10, bullet_color=TEAL,
    )

    add_rect(s3, 0.55, 6.02, 12.23, 0.82, AMBER_LIGHT, line_color=AMBER, line_pt=1.0, rounded=True)
    add_textbox(
        s3, 0.82, 6.13, 11.7, 0.62,
        "Phạm vi đồ án: Bảo vệ dữ liệu trên đường truyền (Data in Transit) bằng Server-side TLS (1-way TLS). Các tấn công tầng dữ liệu từ Client hợp lệ (Model Poisoning) hoặc Honest-but-Curious Server thuộc hướng phát triển (mTLS + Differential Privacy).",
        font_size=13, bold=False, color=TEXT_MAIN, line_spacing=1.22,
    )

    set_notes(
        s3,
        """[PHÂN CÔNG & THỜI LƯỢNG] Ngô Gia Thịnh (Trưởng nhóm) — ~60 giây.

[LỜI THUYẾT TRÌNH GỢI Ý]
"Đầu tiên, vì sao Học liên kết vẫn cần bảo mật kênh truyền? Trong Federated Learning, dữ liệu thô đúng là nằm lại trên máy khách, nhưng mỗi vòng huấn luyện các Client đều gửi bộ trọng số mô hình và chỉ số đánh giá về Server.
Ở chế độ mặc định phát triển cục bộ của Flower, toàn bộ dữ liệu này đi qua gRPC/HTTP2 không mã hóa. Điều này dẫn tới 3 nguy cơ lớn: kẻ tấn công cùng mạng có thể nghe lén bằng Wireshark; chỉnh sửa gói tin theo kiểu MITM; hoặc dựng một máy chủ giả mạo để đánh lừa Client.
Vì vậy, nhóm đặt ra mục tiêu triển khai Server-side TLS 1.3 bằng OpenSSL để đảm bảo trọn vẹn 3 thuộc tính: Tính bí mật (Confidentiality), Tính toàn vẹn (Integrity) và Xác thực danh tính máy chủ (Server Authentication), đồng thời chặn hoàn toàn kết nối không mã hóa.
Tiếp theo, em xin trình bày phần Cơ sở lý thuyết về PKI, X.509v3 và TLS 1.3."

[LƯU Ý TRẢ LỜI] Nếu thầy hỏi "TLS có chống được đầu độc mô hình không?": Trả lời rõ TLS chỉ bảo vệ Data in Transit chống kẻ tấn công ngoài kênh truyền; chống đầu độc mô hình từ Client độc hại cần kết hợp mTLS (xác thực Client) và thuật toán tổng hợp bền vững / Differential Privacy.""",
    )

    # =========================================================================
    # SLIDE 4: PKI, X.509v3 & TLS 1.3 Theory
    # =========================================================================
    s4 = new_slide(prs)
    add_header_footer(
        s4, "PHẦN 02", "2. CƠ SỞ LÝ THUYẾT: PKI, X.509v3 & TLS 1.3",
        "Nền tảng mật mã học giúp xác thực máy chủ và mã hóa kênh truyền trong Flower", 4,
    )

    cards = [
        (
            "Hạ tầng PKI & Root CA",
            BLUE_ACCENT,
            [
                ("Root CA tự ký: ", "Cặp khóa RSA 4096-bit, thời hạn 10 năm."),
                ("Basic Constraints: ", "CA:TRUE, pathlen:0 — cấm tạo CA trung gian trái phép."),
                ("Key Usage: ", "keyCertSign, cRLSign (ký chứng chỉ chuẩn RFC 5280)."),
                ("Phân phối tin cậy: ", "Chỉ phát tán tệp công khai ca.crt; khóa ca.key giữ bí mật tuyệt đối."),
            ],
        ),
        (
            "Chứng chỉ Server X.509v3",
            TEAL,
            [
                ("Khóa Server: ", "RSA 2048-bit ký SHA-256 bởi Root CA (hạn 1 năm)."),
                ("SAN (Bắt buộc): ", "DNS:localhost, IP:127.0.0.1 — gRPC/BoringSSL kiểm tra trực tiếp SAN."),
                ("EKU = serverAuth: ", "Giới hạn chỉ dùng để xác thực TLS Web Server."),
                ("Cơ chế xác minh: ", "Khớp chuỗi CA → hạn dùng → SAN → chữ ký số RSA-PSS."),
            ],
        ),
        (
            "Giao thức TLS 1.3 (RFC 8446)",
            NAVY_MID,
            [
                ("Bắt tay 1-RTT: ", "Nhanh hơn TLS 1.2, loại bỏ toàn bộ thuật toán lỗi thời (RC4, SHA-1)."),
                ("Trao đổi khóa X25519: ", "Mang lại Perfect Forward Secrecy (PFS) cho từng phiên."),
                ("Mã hóa AEAD: ", "TLS_CHACHA20_POLY1305_SHA256 bảo vệ cả bí mật & toàn vẹn."),
                ("Ẩn Certificate: ", "Thông điệp Certificate được mã hóa ngay sau ServerHello."),
            ],
        ),
    ]
    for i, (title, col, items) in enumerate(cards):
        x = 0.55 + i * 4.18
        add_card(s4, x, 1.48, 3.92, 5.25, title, accent_color=col, bg_color=WHITE)
        add_bullets(s4, x + 0.18, 2.22, 3.55, 4.35, items, font_size=14, space_after=11, bullet_color=col)

    set_notes(
        s4,
        """[PHÂN CÔNG & THỜI LƯỢNG] Ngô Gia Thịnh (Trưởng nhóm) — ~60 giây.

[LỜI THUYẾT TRÌNH GỢI Ý]
"Tiếp theo, em xin trình bày 3 trụ cột lý thuyết mà nhóm áp dụng trong đồ án:
- Thứ nhất là Hạ tầng khóa công khai PKI: Nhóm tạo một Root CA tự ký dùng khóa RSA 4096-bit với thuộc tính CA:TRUE và pathlen:0 để đảm bảo không ai có thể tạo thêm CA trung gian trái phép.
- Thứ hai là chứng chỉ Server chuẩn X.509v3: Điểm kỹ thuật rất quan trọng là gRPC hiện đại không còn chỉ tin vào trường Common Name (CN) nữa mà bắt buộc kiểm tra trường Subject Alternative Name (SAN) gồm cả DNS:localhost và IP:127.0.0.1, đi kèm Extended Key Usage là serverAuth.
- Thứ ba là giao thức TLS 1.3 theo chuẩn RFC 8446: rút gọn bắt tay còn 1-RTT, bắt buộc trao đổi khóa tạm X25519 mang lại Perfect Forward Secrecy, mã hóa AEAD bằng ChaCha20-Poly1305 và đặc biệt là mã hóa luôn thông điệp Certificate ngay sau ServerHello để kẻ nghe lén trên Wireshark không thấy được chứng chỉ."

[LƯU Ý TRẢ LỜI] Nếu thầy hỏi "Perfect Forward Secrecy (PFS) là gì?": Dù sau này khóa riêng server.key có bị lộ thì kẻ nghe lén vẫn không giải mã được các phiên cũ vì khóa phiên được sinh tạm thời qua X25519 (ECDHE) và hủy ngay sau phiên.""",
    )

    # =========================================================================
    # SLIDE 5: System Architecture (Figure 1)
    # =========================================================================
    s5 = new_slide(prs)
    add_header_footer(
        s5, "PHẦN 03", "3. KIẾN TRÚC TỔNG THỂ HỆ THỐNG",
        "Tách biệt Tầng PKI (OpenSSL 3.2.1) và Tầng Huấn luyện Học liên kết (Flower 1.46.0 + gRPC/TLS 1.3)", 5,
    )
    add_picture_fit(s5, FIG_DIR / "fig1_architecture.png", 0.55, 1.32, 12.23, 5.00)
    add_rect(s5, 0.55, 6.42, 12.23, 0.54, BLUE_LIGHT, line_color=BORDER_SOFT, line_pt=0.9, rounded=True)
    add_textbox(
        s5, 0.78, 6.50, 11.8, 0.38,
        "Mô hình: LogisticRegression (scikit-learn)  •  Dữ liệu: Iris (150 mẫu, StratifiedKFold 60/60 + 30 Test)  •  Tổng hợp: FedAvg",
        font_size=12.2, bold=True, color=NAVY_DEEP, align=PP_ALIGN.CENTER,
    )

    set_notes(
        s5,
        """[PHÂN CÔNG & THỜI LƯỢNG] Ngô Gia Thịnh (Trưởng nhóm) — ~50 giây.

[LỜI THUYẾT TRÌNH GỢI Ý]
"Trên hình là kiến trúc tổng thể 2 tầng của hệ thống mà nhóm thiết kế:
- Ở tầng trên (Tầng PKI Offline): OpenSSL 3.2.1 đóng vai trò tạo Root CA (ca.key, ca.crt) và ký chứng chỉ cho Flower Server (server.crt). Đồng thời nhóm tạo sẵn bộ chứng chỉ kiểm thử âm tính gồm fake_ca.crt và server_bad_san.crt để thử nghiệm các tình huống giả mạo.
- Ở tầng dưới (Tầng Huấn luyện FL): Flower Server lắng nghe tại 127.0.0.1:8080, nạp bộ chứng chỉ TLS; 2 Flower Clients nạp tệp công khai ca.crt để xác thực Server. Toàn bộ trọng số mô hình Logistic Regression huấn luyện trên tập Iris (chia phân tầng 60 mẫu mỗi Client) và chỉ số đánh giá đều đi qua kênh mã hóa TLS 1.3. Ở giữa là công cụ Wireshark bắt gói trên loopback để đối chứng trực tiếp." """,
    )

    # =========================================================================
    # SLIDE 6: TLS 1.3 Handshake Flow (Figure 2)
    # =========================================================================
    s6 = new_slide(prs)
    add_header_footer(
        s6, "PHẦN 03", "4. QUY TRÌNH BẮT TAY TLS 1.3 & XÁC THỰC CHỨNG CHỈ",
        "Diễn biến 6 bước bắt tay 1-RTT ghi nhận thực tế giữa Flower Client và Flower Server", 6,
    )
    add_picture_fit(s6, FIG_DIR / "fig2_tls13_handshake.png", 0.55, 1.32, 12.23, 5.00)
    add_rect(s6, 0.55, 6.42, 12.23, 0.54, TEAL_LIGHT, line_color=TEAL, line_pt=0.9, rounded=True)
    add_textbox(
        s6, 0.78, 6.50, 11.8, 0.38,
        "Điểm nhấn RFC 8446: Ngay sau ServerHello (Bước 3), gói Certificate đã được mã hóa trong Application Data (khớp gói #35 trên Wireshark).",
        font_size=12.0, bold=True, color=NAVY_DEEP, align=PP_ALIGN.CENTER,
    )

    set_notes(
        s6,
        """[PHÂN CÔNG & THỜI LƯỢNG] Ngô Gia Thịnh (Trưởng nhóm) — ~50 giây (slide cuối của Thịnh, chuyển giao cho Tân).

[LỜI THUYẾT TRÌNH GỢI Ý]
"Đây là sơ đồ trình tự 6 bước bắt tay TLS 1.3 giữa Flower Client và Server:
- Bước 1–2: Sau bắt tay TCP, Client gửi ClientHello mang theo danh sách Cipher Suite TLS 1.3 và khóa chia sẻ tạm X25519.
- Bước 3: Server phản hồi ServerHello kèm khóa X25519 của mình. Ngay tại đây, hai bên đã tính được khóa phiên tạm nên toàn bộ thông điệp Certificate, CertificateVerify (ký RSA-PSS) và Finished đều được mã hóa ngay lập tức.
- Bước 4: Client giải mã và kiểm tra nghiêm ngặt chứng chỉ Server: có đúng do ca.crt ký không, có khớp SAN 127.0.0.1/localhost không, có đúng mục đích serverAuth không. Nếu sai bất kỳ điều kiện nào, kết nối bị hủy ngay (như nhóm sẽ chứng minh ở 4 test âm tính).
- Bước 5–6: Nếu hợp lệ, Client gửi Finished và toàn bộ trọng số huấn luyện FL đi trong vùng mã hóa AEAD ChaCha20-Poly1305.
Sau đây, xin mời bạn Võ Đình Tân tiếp tục trình bày phần Triển khai mã nguồn, Kết quả thực nghiệm kiểm thử và Kết luận của nhóm." """,
    )

    # =========================================================================
    # SLIDE 7: Implementation Overview (OpenSSL + Flower)
    # =========================================================================
    s7 = new_slide(prs)
    add_header_footer(
        s7, "PHẦN 03", "5. TRIỂN KHAI PKI OPENSSL & TÍCH HỢP VÀO FLOWER",
        "Tự động hóa sinh chứng chỉ bằng OpenSSL 3.2.1 và chuyển đổi linh hoạt No-TLS / TLS qua CLI", 7,
    )

    add_card(s7, 0.55, 1.45, 6.02, 5.38, "Quy trình sinh PKI (scripts/generate_certs.ps1)", accent_color=BLUE_ACCENT, bg_color=WHITE)
    add_rect(s7, 0.78, 2.15, 5.56, 3.62, RGBColor(0x0F, 0x17, 0x2A), rounded=True)
    add_textbox(
        s7, 0.94, 2.28, 5.25, 3.40,
        "# 1. Tạo Root CA (RSA 4096, CA:TRUE, pathlen:0)\n"
        "openssl genrsa -out certs/ca.key 4096\n"
        "openssl req -x509 -new -key certs/ca.key -sha256 \\\n"
        "  -config certs/ca.cnf -extensions v3_ca -out certs/ca.crt\n\n"
        "# 2. Tạo Server Key (RSA 2048) & ký kèm SAN + EKU\n"
        "openssl genrsa -out certs/server.key 2048\n"
        "openssl x509 -req -in certs/server.csr -CA certs/ca.crt \\\n"
        "  -CAkey certs/ca.key -extfile certs/server.ext \\\n"
        "  -out certs/server.crt -days 365 -sha256\n\n"
        "# 3. Xác minh chuỗi tin cậy -> OK\n"
        "openssl verify -CAfile certs/ca.crt certs/server.crt",
        font_size=10.8, color=RGBColor(0xE2, 0xE8, 0xF0), font_name="Consolas", line_spacing=1.18,
    )
    add_textbox(
        s7, 0.78, 5.95, 5.56, 0.72,
        "An toàn khóa bí mật: Tệp .gitignore và script đóng gói loại trừ hoàn toàn *.key và *.srl khỏi mã nguồn chia sẻ.",
        font_size=12.5, bold=True, color=NAVY_DEEP,
    )

    add_card(s7, 6.78, 1.45, 6.00, 5.38, "Tích hợp TLS vào Flower (server.py & client.py)", accent_color=TEAL, bg_color=WHITE)
    add_rect(s7, 7.00, 2.15, 5.56, 3.62, RGBColor(0x0F, 0x17, 0x2A), rounded=True)
    add_textbox(
        s7, 7.16, 2.28, 5.25, 3.40,
        "# Flower Server (src/server.py)\n"
        "certificates = (\n"
        "    args.ca_cert.read_bytes(),\n"
        "    args.cert.read_bytes(),\n"
        "    args.key.read_bytes(),\n"
        ") if args.tls else None\n"
        "fl.server.start_server(..., certificates=certificates)\n\n"
        "# Flower Client (src/client.py)\n"
        "root_certs = None if not args.tls else \\\n"
        "             Path(args.ca_cert).read_bytes()\n"
        "fl.client.start_client(\n"
        "    server_address='127.0.0.1:8080',\n"
        "    root_certificates=root_certs,\n"
        "    insecure=(not args.tls),  # Chống hạ cấp!\n"
        ")",
        font_size=10.8, color=RGBColor(0xE2, 0xE8, 0xF0), font_name="Consolas", line_spacing=1.18,
    )
    add_textbox(
        s7, 7.00, 5.95, 5.56, 0.72,
        "Tương thích: Bộ chứng chỉ OpenSSL này dùng chung được cho cả Flower SuperLink / SuperNode (--ssl-certfile, --root-certificates).",
        font_size=12.5, bold=True, color=NAVY_DEEP,
    )

    set_notes(
        s7,
        """[PHÂN CÔNG & THỜI LƯỢNG] Võ Đình Tân — ~60 giây (phụ trách toàn bộ phần Triển khai, Thực nghiệm & Kết luận: Slide 7–12).

[LỜI THUYẾT TRÌNH GỢI Ý]
"Cảm ơn bạn Thịnh. Tiếp theo, em là Võ Đình Tân xin trình bày phần triển khai kỹ thuật và toàn bộ kết quả thực nghiệm kiểm chứng của Nhóm 10.
Về phần triển khai, nhóm viết script tự động hóa hoàn toàn hai phần:
- Bên trái là quy trình sinh PKI bằng OpenSSL 3.2.1. Nhóm gặp và xử lý một lỗi phổ biến là lệnh `openssl req -x509` không hỗ trợ cờ `-extfile`, nên phải cấu hình section `[v3_ca]` trong tệp `ca.cnf` và truyền qua `-config` và `-extensions v3_ca`. Tất cả khóa bí mật `*.key` đều được bảo vệ bằng `.gitignore`.
- Bên phải là mã nguồn tích hợp vào Flower Server và Client. Chỉ với cờ dòng lệnh `--tls`, nhóm có thể bật hoặc tắt mã hóa để đo đạc đối chứng. Phía Server nạp bộ 3 tệp PEM (ca.crt, server.crt, server.key); phía Client nạp `ca.crt` vào tham số `root_certificates` và đặt `insecure=False`.
Đặc biệt, bộ chứng chỉ X.509v3 này hoàn toàn tương thích nếu nâng cấp lên kiến trúc triển khai mới Flower SuperLink/SuperNode." """,
    )

    # =========================================================================
    # SLIDE 8: Test 1 — OpenSSL PKI & s_client (Figure 3)
    # =========================================================================
    s8 = new_slide(prs)
    add_header_footer(
        s8, "PHẦN 04", "6. THỰC NGHIỆM 1: XÁC MINH PKI & BẮT TAY TLS 1.3",
        "Kiểm chứng trực tiếp Flower Server bằng openssl verify và openssl s_client", 8,
    )
    add_picture_fit(s8, FIG_DIR / "fig3_pki_and_sclient.png", 0.55, 1.32, 7.95, 5.55)

    add_card(s8, 8.72, 1.35, 4.06, 5.50, "Kết quả ghi nhận thực tế", accent_color=TEAL, bg_color=WHITE)
    add_bullets(
        s8, 8.90, 2.08, 3.72, 4.55,
        [
            ("Chuỗi tin cậy PKI: ", "openssl verify trả về OK; hàm băm SHA-256 khóa công khai của server.crt và server.key khớp tuyệt đối."),
            ("Giao thức đàm phán: ", "TLSv1.3 (mới nhất, an toàn nhất)."),
            ("Cipher Suite: ", "TLS_CHACHA20_POLY1305_SHA256."),
            ("Trao đổi khóa & Chữ ký: ", "X25519 (253 bits, PFS) và RSA-PSS (SHA256)."),
            ("Mã xác minh cuối: ", "Verify return code: 0 (ok)."),
            ("Xác nhận 1-way TLS: ", "No client certificate CA names sent."),
        ],
        font_size=13.5, space_after=9, bullet_color=TEAL,
    )

    set_notes(
        s8,
        """[PHÂN CÔNG & THỜI LƯỢNG] Võ Đình Tân — ~50 giây.

[LỜI THUYẾT TRÌNH GỢI Ý]
"Bước sang phần thực nghiệm, đầu tiên nhóm kiểm chứng trực tiếp bằng công cụ OpenSSL 3.2.1:
- Ở nửa trên của hình, `openssl verify` xác nhận chứng chỉ Server hợp lệ trước Root CA; đồng thời khi kiểm thử ngược bằng Fake CA thì OpenSSL báo lỗi `error 20` đúng như kỳ vọng.
- Ở nửa dưới, khi chạy `openssl s_client` kết nối thẳng vào Flower Server đang bật TLS tại 127.0.0.1:8080, kết quả xác nhận đàm phán thành công TLS 1.3, bộ mã `TLS_CHACHA20_POLY1305_SHA256`, khóa tạm `X25519`, chữ ký `RSA-PSS` và `Verify return code: 0 (ok)`. Dòng 'No client certificate CA names sent' cũng khẳng định đúng kiến trúc 1-way TLS." """,
    )

    # =========================================================================
    # SLIDE 9: Test 2a–2d — 4 Negative Tests (Figure 4)
    # =========================================================================
    s9 = new_slide(prs)
    add_header_footer(
        s9, "PHẦN 04", "7. THỰC NGHIỆM 2: 4 KỊCH BẢN KIỂM THỬ ÂM TÍNH",
        "Chứng minh Flower/gRPC thực sự chặn mọi nỗ lực giả mạo chứng chỉ, sai SAN và hạ cấp giao thức", 9,
    )
    add_picture_fit(s9, FIG_DIR / "fig4_negative_tests.png", 0.55, 1.32, 8.20, 5.55)

    add_card(s9, 8.95, 1.35, 3.83, 5.50, "4/4 Kịch bản đều BỊ CHẶN", accent_color=RED_SOFT, bg_color=WHITE)
    add_bullets(
        s9, 9.13, 2.08, 3.50, 4.60,
        [
            ("Test 2a (Fake CA): ", "Từ chối ngay với lỗi CERTIFICATE_VERIFY_FAILED → chống MITM."),
            ("Test 2b (No CA / OS Store): ", "Từ chối vì Self-signed CA chưa tin cậy mặc định."),
            ("Test 2c (Sai SAN): ", "Dù đúng Root CA ký nhưng SAN = wrong-domain.local → lỗi Hostname Verification Check failed."),
            ("Test 2d (Plaintext → TLS): ", "Server ngắt kết nối ngay (End of TCP stream) → chống hạ cấp."),
        ],
        font_size=13.5, space_after=11, bullet_color=RED_SOFT,
    )

    set_notes(
        s9,
        """[PHÂN CÔNG & THỜI LƯỢNG] Võ Đình Tân — ~60 giây.

[LỜI THUYẾT TRÌNH GỢI Ý]
"Để chắc chắn hệ thống thực sự kiểm tra bảo mật chặt chẽ chứ không chỉ chạy qua loa, nhóm xây dựng 4 kịch bản tấn công và sai cấu hình tự động:
- Test 2a: Client dùng một CA giả mạo (fake_ca.crt) → gRPC lập tức ngắt kết nối với lỗi CERTIFICATE_VERIFY_FAILED.
- Test 2b: Client không truyền Root CA tự ký mà dùng kho tin cậy mặc định của hệ điều hành → cũng bị chặn ngay, chứng minh không hề tin cậy bừa bãi chứng chỉ tự ký.
- Test 2c: Trường hợp rất hay là Server dùng chứng chỉ DO CHÍNH Root CA thật ký, nhưng SAN ghi sai là `wrong-domain.local` → Client lập tức phát hiện lỗi `Hostname Verification Check failed`.
- Test 2d: Client cố tình kết nối Plaintext vào Server đang bật TLS → Server đóng ngay luồng TCP.
Cả 4 kịch bản đều thoát với Exit Code = 1, đạt 100%. Tiếp theo, em xin trình bày bằng chứng bắt gói tin thực tế trên Wireshark 5.0.0." """,
    )

    # =========================================================================
    # SLIDE 10: Test 3 — Wireshark/TShark 5.0.0 Comparison (Figure 5)
    # =========================================================================
    s10 = new_slide(prs)
    add_header_footer(
        s10, "PHẦN 04", "8. THỰC NGHIỆM 3: PHÂN TÍCH GÓI TIN WIRESHARK 5.0.0",
        "Bắt gói tin thực tế trên Npcap Loopback (cổng 8080) — Đối chứng trực tiếp No-TLS vs TLS 1.3", 10,
    )
    add_picture_fit(s10, FIG_DIR / "fig5_wireshark_comparison.png", 0.55, 1.32, 8.20, 5.55)

    add_card(s10, 8.95, 1.35, 3.83, 2.65, "Chế độ No-TLS (Lộ bản rõ)", accent_color=RED_SOFT, bg_color=RED_LIGHT)
    add_bullets(
        s10, 9.13, 2.02, 3.50, 1.85,
        [
            ("6 gói tin bị lộ: ", "Tìm thấy nguyên văn chuỗi CLIENT_0_SECRET_METRICS_DEMO."),
            ("Gói #81 (173 bytes): ", "Đọc rõ đường dẫn gRPC, tên trường client_tag, accuracy và giá trị 0.9333."),
        ],
        font_size=13.2, space_after=8, bullet_color=RED_SOFT,
    )

    add_card(s10, 8.95, 4.18, 3.83, 2.67, "Chế độ TLS 1.3 (An toàn)", accent_color=TEAL, bg_color=TEAL_LIGHT)
    add_bullets(
        s10, 9.13, 4.85, 3.50, 1.85,
        [
            ("0 gói tin bị lộ: ", "Lọc chuỗi nhạy cảm trả về 0 kết quả."),
            ("Gói #98 (195 bytes): ", "Chỉ thấy 5 byte header TLS (17 03 03 00 92) + bản mã AEAD ngẫu nhiên."),
        ],
        font_size=13.2, space_after=8, bullet_color=TEAL,
    )

    set_notes(
        s10,
        """[PHÂN CÔNG & THỜI LƯỢNG] Võ Đình Tân — ~60 giây.

[LỜI THUYẾT TRÌNH GỢI Ý]
"Bằng chứng trực quan nhất là thực nghiệm bắt gói tin thật bằng Wireshark/TShark 5.0.0 trên giao diện Npcap Loopback ở cổng 8080:
- Ở khung trên (chế độ No-TLS): khi giải mã cổng 8080 sang HTTP/2 và lọc chuỗi đánh dấu `CLIENT_0_SECRET_METRICS_DEMO`, Wireshark bắt được tới 6 gói tin. Nhìn vào Hex/ASCII của gói số 81, chúng ta đọc rõ từng chữ `Success`, `client_tag`, `CLIENT_0_SECRET_METRICS_DEMO` và `accuracy`.
- Ở khung dưới (chế độ TLS 1.3): Wireshark hiển thị đúng luồng bắt tay TLS 1.3 (#33 Client Hello, #35 Server Hello + Application Data đã mã hóa cả Certificate, #37 Finished). Toàn bộ dữ liệu FL sau đó là `TLSv1.3 Application Data`. Lọc lại chuỗi nhạy cảm ra đúng 0 gói tin, và gói #98 chỉ còn 5 byte header `17 03 03 00 92` kèm bản mã hoàn toàn ngẫu nhiên. Hai tệp `.pcapng` thật cũng đã được đính kèm trong bài nộp để kiểm chứng." """,
    )

    # =========================================================================
    # SLIDE 11: Test 4 — Benchmark Accuracy & Performance (Figure 6)
    # =========================================================================
    s11 = new_slide(prs)
    add_header_footer(
        s11, "PHẦN 04", "9. THỰC NGHIỆM 4: ĐÁNH GIÁ ĐỘ CHÍNH XÁC & HIỆU NĂNG",
        "So sánh lặp lại 3 lần độc lập × 5 vòng huấn luyện FedAvg (2 Clients, tập dữ liệu Iris)", 11,
    )
    add_picture_fit(s11, FIG_DIR / "fig6_benchmark_chart.png", 0.55, 1.32, 12.23, 4.12)

    stats = [
        ("93.33%", "Độ chính xác (Accuracy)", "Đồng nhất ở cả 6 lượt chạy (Log Loss = 0.2239)", TEAL),
        ("4.047 s  vs  3.957 s", "Thời gian trung bình 5 vòng", "Chênh lệch -90.1 ms (-2.23%, trong mức nhiễu OS)", BLUE_ACCENT),
        ("Trong suốt & Khả thi", "Đánh giá chi phí TLS 1.3", "Bắt tay 1-RTT + ChaCha20-Poly1305 overhead cực nhỏ", NAVY_DEEP),
    ]
    for i, (big, title, sub, col) in enumerate(stats):
        x = 0.55 + i * 4.18
        add_rect(s11, x, 5.56, 3.92, 1.40, WHITE, line_color=BORDER_SOFT, line_pt=1.0, rounded=True)
        add_rect(s11, x, 5.56, 0.09, 1.40, col)
        add_textbox(s11, x + 0.20, 5.62, 3.62, 0.42, big, font_size=18.5, bold=True, color=col)
        add_textbox(s11, x + 0.20, 6.06, 3.62, 0.30, title, font_size=13, bold=True, color=NAVY_DEEP)
        add_textbox(s11, x + 0.20, 6.38, 3.62, 0.50, sub, font_size=11.2, color=TEXT_SUB)

    set_notes(
        s11,
        """[PHÂN CÔNG & THỜI LƯỢNG] Võ Đình Tân — ~45 giây.

[LỜI THUYẾT TRÌNH GỢI Ý]
"Một câu hỏi thực tế quan trọng là: Bật mã hóa TLS có làm giảm độ chính xác hay làm chậm hệ thống không?
Nhóm đo lặp lại 3 lần độc lập cho mỗi chế độ, mỗi lần 5 vòng FedAvg:
- Biểu đồ bên phải cho thấy độ chính xác giữ nguyên tuyệt đối 93.33% và hàm mất mát Log Loss là 0.2239 ở cả hai chế độ — chứng minh TLS hoàn toàn trong suốt đối với thuật toán học máy.
- Biểu đồ bên trái cho thấy thời gian chạy trung bình của No-TLS là 4.05 giây còn TLS 1.3 là 3.96 giây (chênh lệch chỉ khoảng 90 mili-giây, nằm trong sai số lập lịch tiến trình của Windows). Nhờ TLS 1.3 chỉ mất 1-RTT và dùng mã hóa đối xứng tốc độ cao ChaCha20-Poly1305, chi phí hiệu năng gần như không đáng kể." """,
    )

    # =========================================================================
    # SLIDE 12: Conclusion, Limitations & Future Work
    # =========================================================================
    s12 = new_slide(prs)
    add_header_footer(
        s12, "PHẦN 05", "10. KẾT LUẬN & HƯỚNG PHÁT TRIỂN",
        "Tổng kết kết quả đạt được của Nhóm 10 và định hướng nâng cấp hệ thống", 12,
    )

    add_card(s12, 0.55, 1.45, 5.95, 4.15, "Kết quả đạt được", accent_color=TEAL, bg_color=WHITE)
    add_bullets(
        s12, 0.80, 2.15, 5.45, 3.30,
        [
            ("PKI OpenSSL chuẩn X.509v3: ", "Root CA RSA 4096-bit + Server Cert có SAN & EKU chuẩn mực."),
            ("Tích hợp TLS 1.3 vào Flower: ", "Hoạt động ổn định, bật/tắt linh hoạt bằng cờ --tls."),
            ("Kiểm thử bảo mật toàn diện: ", "Vượt qua Test 1 (s_client OK), chặn 4/4 ca âm tính, 0 gói lộ trên Wireshark 5.0.0."),
            ("Hiệu năng tối ưu: ", "Bảo toàn 100% độ chính xác (93.33%) với overhead không đáng kể."),
        ],
        font_size=14.2, space_after=10, bullet_color=TEAL,
    )

    add_card(s12, 6.80, 1.45, 5.98, 4.15, "Hạn chế & Hướng phát triển", accent_color=BLUE_ACCENT, bg_color=WHITE)
    add_bullets(
        s12, 7.05, 2.15, 5.48, 3.30,
        [
            ("Nâng cấp lên Mutual TLS (mTLS): ", "Xác thực hai chiều cả Client qua Envoy/Nginx hoặc Flower SuperNode Authentication (ECDSA)."),
            ("Quản lý vòng đời chứng chỉ: ", "Tích hợp CRL/OCSP và tự động xoay vòng khóa (HashiCorp Vault / cert-manager)."),
            ("Bảo mật tầng dữ liệu & mô hình: ", "Kết hợp TLS với Differential Privacy (DP) và Secure Aggregation (SecAgg) chống suy diễn dữ liệu."),
        ],
        font_size=14.2, space_after=11, bullet_color=BLUE_ACCENT,
    )

    add_rect(s12, 0.55, 5.82, 12.23, 1.05, NAVY_DEEP, rounded=True)
    add_textbox(
        s12, 0.80, 5.92, 11.75, 0.45,
        "CẢM ƠN THẦY VÀ CÁC BẠN ĐÃ LẮNG NGHE!",
        font_size=21, bold=True, color=WHITE, align=PP_ALIGN.CENTER,
    )
    add_textbox(
        s12, 0.80, 6.40, 11.75, 0.36,
        "Nhóm 10: Ngô Gia Thịnh (24521687 - TN) • Võ Đình Tân (24521588) • Châu Phước Thọ (24521714) • Trần Minh Thuận (24521746)",
        font_size=12.5, color=CYAN_SOFT, align=PP_ALIGN.CENTER,
    )

    set_notes(
        s12,
        """[PHÂN CÔNG & THỜI LƯỢNG] Võ Đình Tân — ~50 giây (cùng Ngô Gia Thịnh trả lời Q&A).

[LỜI THUYẾT TRÌNH GỢI Ý]
"Tổng kết lại, Nhóm 10 đã hoàn thành đầy đủ các mục tiêu đề ra: xây dựng hạ tầng PKI bằng OpenSSL 3.2.1, tích hợp thành công TLS 1.3 vào Flower, và kiểm chứng thuyết phục qua cả OpenSSL s_client, 4 kịch bản tấn công âm tính, phân tích gói tin thật trên Wireshark 5.0.0 và benchmark hiệu năng.
Trong tương lai, để khắc phục giới hạn của 1-way TLS hiện tại, hệ thống có thể mở rộng theo 3 hướng chính: nâng cấp lên Mutual TLS (hoặc SuperNode Authentication bằng ECDSA) để xác thực ngược cả Client; tích hợp quản lý vòng đời chứng chỉ CRL/OCSP tự động; và kết hợp thêm Differential Privacy cùng Secure Aggregation để bảo vệ sâu ở tầng mô hình.
Bài trình bày của Nhóm 10 đến đây là kết thúc. Em xin cảm ơn PGS.TS. Nguyễn Tấn Cầm và các bạn đã lắng nghe; em và bạn Ngô Gia Thịnh rất mong nhận được các câu hỏi và góp ý từ thầy và các bạn!" """,
    )

    prs.save(str(OUTPUT_PPTX))
    print(f"Successfully built PowerPoint slides: {OUTPUT_PPTX} ({OUTPUT_PPTX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_slides()
