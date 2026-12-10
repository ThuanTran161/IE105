"""Build the complete IE105 Word report directly from Template_Do_An_Mon_Hoc_VN.docx."""

from __future__ import annotations

import copy
from pathlib import Path
import docx
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = PROJECT_ROOT / "Template_Do_An_Mon_Hoc_VN.docx"
FIG_DIR = PROJECT_ROOT / "evidence" / "figures"
OUTPUT_DOCX = PROJECT_ROOT / "Bao_Cao_Do_An_IE105_Flower_OpenSSL_TLS.docx"

COURSE_NAME = "Nhập môn bảo đảm An Toàn Thông Tin"
ADVISOR_NAME = "PGS.TS. Nguyễn Tấn Cầm"
GROUP_NUM = "10"
MEMBERS = [
    ("Ngô Gia Thịnh", "24521687", "Trưởng nhóm"),
    ("Võ Đình Tân", "24521588", "Thành viên"),
    ("Châu Phước Thọ", "24521714", "Thành viên"),
    ("Trần Minh Thuận", "24521746", "Thành viên"),
]


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=65, bottom=65, left=110, right=110) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="1E3A8A"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def prevent_row_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def enable_update_fields_on_open(doc: docx.Document) -> None:
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        upd = OxmlElement("w:updateFields")
        upd.set(qn("w:val"), "true")
        settings.append(upd)


def replace_paragraph_text_preserve_format(paragraph, old_sub: str, new_sub: str) -> None:
    full = paragraph.text
    if old_sub not in full:
        return
    new_full = full.replace(old_sub, new_sub)
    if paragraph.runs:
        paragraph.runs[0].text = new_full
        for r in paragraph.runs[1:]:
            r.text = ""
    else:
        paragraph.text = new_full


def set_member_paragraph(paragraph, name: str, mssv: str, role: str) -> None:
    """Write a cover-page member line with clean aligned tab stops."""
    paragraph.paragraph_format.tab_stops.clear_all()
    paragraph.paragraph_format.tab_stops.add_tab_stop(Cm(7.2), WD_TAB_ALIGNMENT.LEFT)
    paragraph.paragraph_format.tab_stops.add_tab_stop(Cm(10.4), WD_TAB_ALIGNMENT.LEFT)
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(2)

    text_val = f"{name}\t{mssv}\t{role}"
    if paragraph.runs:
        paragraph.runs[0].text = text_val
        paragraph.runs[0].bold = False
        paragraph.runs[0].font.name = "Times New Roman"
        paragraph.runs[0].font.size = Pt(13)
        for r in paragraph.runs[1:]:
            r.text = ""
    else:
        r = paragraph.add_run(text_val)
        r.font.name = "Times New Roman"
        r.font.size = Pt(13)


def add_body_p(doc: docx.Document, text: str, bold_prefix: str = "", space_after: float = 5.0) -> None:
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.24
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        r0.bold = True
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(12)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)


def add_bullet(doc: docx.Document, bold_prefix: str, text: str, space_after: float = 3.5) -> None:
    p = doc.add_paragraph(style="List Paragraph")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.22
    p.paragraph_format.left_indent = Cm(0.85)
    r_dot = p.add_run("• ")
    r_dot.bold = True
    r_dot.font.name = "Times New Roman"
    r_dot.font.size = Pt(12)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(12)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)


def add_code_block(doc: docx.Document, code: str, font_pt: float = 9.0) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    prevent_row_split(tbl.rows[0])
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, "F1F5F9")
    set_cell_margins(cell, top=80, bottom=80, left=130, right=130)
    set_table_borders(tbl, color="CBD5E1")
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.12
    r = p.add_run(code.strip("\n"))
    r.font.name = "Consolas"
    r.font.size = Pt(font_pt)
    r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_styled_table(
    doc: docx.Document,
    headers: list[str],
    rows: list[list[str]],
    caption: str,
    col_widths: list[float] | None = None,
) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="CBD5E1")

    hdr_row = tbl.rows[0]
    prevent_row_split(hdr_row)
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))

    for j, text in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "1E3A8A")
        set_cell_margins(cell, top=75, bottom=75, left=95, right=95)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        if col_widths:
            cell.width = Cm(col_widths[j])

    for i, row_vals in enumerate(rows):
        row = tbl.rows[i + 1]
        prevent_row_split(row)
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row_vals):
            cell = row.cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=55, bottom=55, left=95, right=95)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.13
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(10.5)
            if j == 0 and (val.startswith("Test ") or val.startswith("Trung bình")):
                r.bold = True
            if col_widths:
                cell.width = Cm(col_widths[j])

    cap = doc.add_paragraph(style="Caption")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(4)
    cap.paragraph_format.space_after = Pt(7)
    rc = cap.add_run(caption)
    rc.italic = True
    rc.bold = True
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(11)


def add_figure(doc: docx.Document, img_name: str, caption: str, width_inches: float = 5.9) -> None:
    img_path = FIG_DIR / img_name
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(img_path), width=Inches(width_inches))

    cap = doc.add_paragraph(style="Caption")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(2)
    cap.paragraph_format.space_after = Pt(8)
    rc = cap.add_run(caption)
    rc.italic = True
    rc.bold = True
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(11)


def add_heading(doc: docx.Document, text: str, level: int = 1, page_break_before: bool = False) -> None:
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.space_before = Pt(0 if page_break_before else (9 if level == 1 else 7))
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    if page_break_before:
        p.paragraph_format.page_break_before = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"


def build_report() -> None:
    doc = docx.Document(str(TEMPLATE_PATH))
    enable_update_fields_on_open(doc)

    # Tighten TOC styles slightly so the entire Table of Contents fits comfortably on Page 2 (zero blank Page 3!)
    for style in doc.styles:
        sname = style.name.lower()
        if sname in ("toc 1", "toc 2", "toc 3"):
            style.paragraph_format.space_before = Pt(1.0)
            style.paragraph_format.space_after = Pt(1.5)
            style.paragraph_format.line_spacing = 1.05
        elif sname == "toc heading":
            style.paragraph_format.space_before = Pt(0)
            style.paragraph_format.space_after = Pt(6)

    # 0. Update running header cleanly on ONE single line (left: course, right: Nhóm 10)
    for sec in doc.sections:
        for p in sec.header.paragraphs:
            if "<Tên môn học>" in p.text or "Nhóm" in p.text:
                p.paragraph_format.tab_stops.clear_all()
                p.paragraph_format.tab_stops.add_tab_stop(Cm(16.0), WD_TAB_ALIGNMENT.RIGHT)
                new_hdr = f"Báo cáo Đồ án {COURSE_NAME}\tNhóm {GROUP_NUM}"
                if p.runs:
                    p.runs[0].text = new_hdr
                    p.runs[0].font.name = "Times New Roman"
                    p.runs[0].font.size = Pt(11)
                    for r in p.runs[1:]:
                        r.text = ""
                else:
                    r = p.add_run(new_hdr)
                    r.font.name = "Times New Roman"
                    r.font.size = Pt(11)

    # 1. Update cover page placeholders (preserve all UIT cover formatting)
    for p in doc.paragraphs[:18]:
        replace_paragraph_text_preserve_format(
            p,
            "<TÊN ĐỀ TÀI>",
            "TRIỂN KHAI GIAO TIẾP AN TOÀN TRONG FLOWER (FEDERATED LEARNING) BẰNG OPENSSL",
        )
        replace_paragraph_text_preserve_format(
            p,
            "<Mã lớp> - <Tên môn học>",
            f"IE105 - {COURSE_NAME}",
        )
        replace_paragraph_text_preserve_format(p, "<Tên giảng viên>", ADVISOR_NAME)
        replace_paragraph_text_preserve_format(p, "<STT Nhóm>", GROUP_NUM)
        replace_paragraph_text_preserve_format(
            p,
            "<Thời gian bắt đầu> - <Thời gian kết thúc>",
            "Học kỳ 1, Năm học 2026 - 2027",
        )
        if "Thời gian thực hiện" in p.text:
            p.paragraph_format.space_before = Pt(10)

    # Populate all 4 members on Cover Page (template has 3 lines: P[13], P[14], P[15])
    set_member_paragraph(doc.paragraphs[13], *MEMBERS[0])
    set_member_paragraph(doc.paragraphs[14], *MEMBERS[1])
    set_member_paragraph(doc.paragraphs[15], *MEMBERS[2])

    p15_el = doc.paragraphs[15]._p
    p_mem4_el = copy.deepcopy(p15_el)
    p15_el.addnext(p_mem4_el)
    mem4_p = docx.text.paragraph.Paragraph(p_mem4_el, doc)
    set_member_paragraph(mem4_p, *MEMBERS[3])

    # Remove 1 blank spacer line on Cover Page (P[9]) so 4 members fit cleanly on Page 1
    body = doc.element.body
    p9_el = doc.paragraphs[9]._p
    body.remove(p9_el)

    # 2. Remove placeholder template body elements AFTER the TOC <w:sdt>
    children = list(body)
    sdt_idx = next(i for i, el in enumerate(children) if el.tag.rsplit("}", 1)[-1] == "sdt")
    for el in children[sdt_idx + 1 :]:
        if el.tag.rsplit("}", 1)[-1] == "sectPr":
            continue
        body.remove(el)

    # =========================================================================
    # DANH SÁCH HÌNH, BẢNG
    # =========================================================================
    add_heading(doc, "DANH SÁCH HÌNH, BẢNG", level=1, page_break_before=True)
    add_body_p(doc, "Danh sách hình minh họa:", bold_prefix="", space_after=3)
    for fig_item in [
        "Hình 1. Kiến trúc hệ thống giao tiếp an toàn trong Flower (Federated Learning) với OpenSSL TLS 1.3.",
        "Hình 2. Quy trình bắt tay TLS 1.3 (1-RTT) và xác thực chứng chỉ X.509v3 trong Flower.",
        "Hình 3. Minh chứng OpenSSL 3.2.1: Xác minh chứng chỉ X.509v3 và bắt tay TLS 1.3 (Test 1).",
        "Hình 4. Minh chứng 4 kịch bản kiểm thử âm tính (Test 2a, 2b, 2c, 2d).",
        "Hình 5. So sánh phân tích gói tin Wireshark/TShark 5.0.0 giữa chế độ No-TLS và TLS 1.3.",
        "Hình 6. Biểu đồ so sánh thời gian thực thi và độ chính xác mô hình giữa No-TLS và TLS 1.3.",
    ]:
        add_bullet(doc, "", fig_item)

    add_body_p(doc, "Danh sách bảng biểu:", bold_prefix="", space_after=3)
    for tbl_item in [
        "Bảng 1. Danh mục các chứng chỉ số X.509v3 được sinh và sử dụng trong đồ án.",
        "Bảng 2. Cấu hình môi trường phần mềm và công cụ thực nghiệm.",
        "Bảng 3. Tổng hợp kết quả 4 kịch bản kiểm thử âm tính (chống giả mạo Server và hạ cấp giao thức).",
        "Bảng 4. Kết quả đo hiệu năng và độ chính xác giữa chế độ No-TLS và TLS 1.3 (3 lần × 5 vòng).",
    ]:
        add_bullet(doc, "", tbl_item)

    # =========================================================================
    # TÓM TẮT
    # =========================================================================
    add_heading(doc, "TÓM TẮT", level=1, page_break_before=True)
    add_body_p(
        doc,
        "Học liên kết (Federated Learning – FL) cho phép nhiều máy khách (Client) cùng huấn luyện một mô hình học máy chung dưới sự điều phối của máy chủ trung tâm (Server) mà không cần chia sẻ dữ liệu thô ra khỏi thiết bị cục bộ. Tuy nhiên, ở chế độ cấu hình mặc định phục vụ phát triển cục bộ của framework Flower (flwr), kênh truyền mạng giữa Server và Client sử dụng gRPC/HTTP2 không mã hóa (plaintext). Điều này tạo ra các lỗ hổng an ninh nghiêm trọng như nghe lén trọng số mô hình và chỉ số đánh giá (Eavesdropping), tấn công xen giữa chỉnh sửa gói tin (MITM Tampering) và giả mạo máy chủ (Rogue Server).",
    )
    add_body_p(
        doc,
        f"Trong đồ án môn {COURSE_NAME} (IE105), Nhóm {GROUP_NUM} tập trung thiết kế, triển khai và kiểm chứng giải pháp bảo mật kênh truyền cho Flower bằng giao thức TLS 1.3 thông qua công cụ OpenSSL 3.2.1. Các kết quả chính đạt được bao gồm: (1) xây dựng Hạ tầng khóa công khai (PKI) tự ký với Root CA (RSA 4096-bit, CA:TRUE, pathlen:0) và chứng chỉ Server X.509v3 chuẩn (RSA 2048-bit, đầy đủ Subject Alternative Name và Extended Key Usage = serverAuth); (2) tích hợp Server-side TLS vào ứng dụng Flower Server và Client huấn luyện mô hình Logistic Regression trên tập dữ liệu Iris; (3) thực hiện đầy đủ 4 nhóm kiểm thử thực nghiệm gồm xác minh bắt tay TLS 1.3 bằng openssl s_client (Verify return code: 0), 4 ca kiểm thử từ chối chứng chỉ không hợp lệ/sai SAN/hạ cấp giao thức, bắt và phân tích gói tin trực tiếp bằng Wireshark/TShark 5.0.0 trên Npcap Loopback (No-TLS lộ 6 gói chứa chuỗi plaintext so với 0 gói ở chế độ TLS 1.3), và đo hiệu năng cho thấy TLS 1.3 giữ nguyên độ chính xác 93.33% với chi phí thời gian gần như không đáng kể.",
    )

    # =========================================================================
    # CHƯƠNG I. TỔNG QUAN
    # =========================================================================
    add_heading(doc, "Chương I. TỔNG QUAN", level=1, page_break_before=True)

    add_heading(doc, "1. Giới thiệu đề tài", level=2)

    add_heading(doc, "1.1. Đặt vấn đề và lý do chọn đề tài", level=3)
    add_body_p(
        doc,
        "Trong bối cảnh các quy định bảo vệ dữ liệu cá nhân ngày càng chặt chẽ, Học liên kết (Federated Learning – FL) nổi lên như một hướng tiếp cận chủ đạo giúp huấn luyện mô hình trí tuệ nhân tạo phân tán mà không phải gom dữ liệu nhạy cảm về máy chủ trung tâm. Framework Flower (flwr) là một trong những nền tảng mã nguồn mở phổ biến nhất hiện nay nhờ tính gọn nhẹ, độc lập với thư viện học máy và khả năng mở rộng linh hoạt.",
    )
    add_body_p(
        doc,
        f"Mặc dù dữ liệu thô không rời khỏi Client, toàn bộ trọng số mô hình (weights/gradients), siêu tham số và chỉ số đánh giá (metrics) vẫn phải trao đổi liên tục qua mạng giữa Flower Server và các Client ở mỗi vòng huấn luyện. Khi chạy ở chế độ mặc định (insecure/No-TLS), lưu lượng gRPC/HTTP2 đi qua mạng dưới dạng bản rõ (plaintext). Một kẻ tấn công trên cùng hạ tầng mạng có thể dễ dàng nghe lén bằng Wireshark, trích xuất thông tin nhạy cảm, hoặc thực hiện tấn công xen giữa (MITM) để tiêm trọng số độc hại. Do đó, việc triển khai cơ chế giao tiếp an toàn sử dụng OpenSSL và TLS là yêu cầu nền tảng và thiết thực, gắn liền trực tiếp với kiến thức cốt lõi của môn {COURSE_NAME} (mật mã khóa công khai, PKI, chứng chỉ số X.509 và giao thức TLS).",
    )

    add_heading(doc, "1.2. Mô hình mối đe dọa và mục tiêu bảo mật (CIA + Authentication)", level=3)
    add_body_p(
        doc,
        "Đồ án xây dựng mô hình mối đe dọa tập trung vào kẻ tấn công trên kênh truyền mạng (Network Attacker) có khả năng nghe lén (Passive Sniffing), chỉnh sửa gói tin (Active MITM) hoặc giả mạo máy chủ điều phối (Rogue Server). Giải pháp Server-side TLS (1-way TLS) đáp ứng 3 mục tiêu bảo mật cốt lõi:",
    )
    add_bullet(doc, "Tính bí mật (Confidentiality): ", "Mã hóa toàn bộ dữ liệu trao đổi trên kênh gRPC/HTTP2 bằng mật mã đối xứng AEAD trong TLS 1.3 (TLS_CHACHA20_POLY1305_SHA256), ngăn chặn hoàn toàn việc đọc lén trọng số mô hình và metrics.")
    add_bullet(doc, "Tính toàn vẹn (Integrity): ", "Mọi bản ghi TLS đều đi kèm thẻ xác thực Poly1305, đảm bảo bất kỳ hành vi sửa đổi gói tin nào trên đường truyền đều bị phát hiện và hủy bỏ tức thì.")
    add_bullet(doc, "Xác thực máy chủ (Server Authentication): ", "Client kiểm tra chuỗi tin cậy chứng chỉ X.509v3 của Server dựa trên Root CA tin cậy, thời hạn hiệu lực, mục đích serverAuth và trường Subject Alternative Name (SAN), ngăn chặn kết nối vào Server giả mạo.")

    add_heading(doc, "2. Cơ sở lý thuyết", level=2)

    add_heading(doc, "2.1. Học liên kết (Federated Learning) và Framework Flower", level=3)
    add_body_p(
        doc,
        "Học liên kết vận hành theo chu trình lặp qua nhiều vòng (rounds): ở mỗi vòng, Server phát tán bộ tham số mô hình toàn cục xuống các Client được chọn; mỗi Client huấn luyện cục bộ trên tập dữ liệu riêng rồi gửi bộ trọng số mới về Server; Server sử dụng chiến lược tổng hợp (phổ biến nhất là FedAvg – trung bình có trọng số theo số lượng mẫu huấn luyện) để cập nhật mô hình toàn cục.",
    )
    add_body_p(
        doc,
        "Trong Flower (phiên bản thực nghiệm flwr 1.46.0), giao tiếp mạng hỗ trợ hai mô hình: (1) Python gRPC API trực tiếp (fl.server.start_server và fl.client.start_client chạy trên gRPC/HTTP2 – thuận tiện cho nghiên cứu, bật/tắt cờ --tls linh hoạt và minh họa trực quan gói tin gRPC vs TLS 1.3 trên Wireshark); và (2) kiến trúc Deployment hiện đại (flower-superlink và flower-supernode tách biệt hạ tầng, cấu hình TLS qua các cờ --ssl-ca-certfile, --ssl-certfile, --ssl-keyfile và --root-certificates). Đồ án triển khai thực nghiệm theo mô hình Python gRPC API để tối ưu độ trực quan của kiểm thử âm tính và phân tích gói tin, đồng thời lưu ý rằng bộ chứng chỉ X.509v3 tạo bởi OpenSSL hoàn toàn tương thích với cả kiến trúc SuperLink/SuperNode mới.",
    )

    add_heading(doc, "2.2. Hạ tầng khóa công khai (PKI), CA và Chứng chỉ số X.509v3", level=3)
    add_body_p(
        doc,
        "PKI (Public Key Infrastructure) là cơ chế tạo lập, phân phối và xác minh sự tin cậy của khóa công khai thông qua tổ chức chứng thực số (Certificate Authority – CA). Mỗi chứng chỉ số chuẩn X.509v3 (RFC 5280) gắn kết định danh thực thể với khóa công khai và được ký số bởi CA. Các trường mở rộng bắt buộc trong triển khai TLS hiện đại gồm:",
    )
    add_bullet(doc, "Basic Constraints: ", "Phân biệt chứng chỉ CA (CA:TRUE, pathlen:0 – không cho phép cấp Intermediate CA trái phép) với chứng chỉ thực thể cuối (CA:FALSE).")
    add_bullet(doc, "Key Usage & Extended Key Usage (EKU): ", "Giới hạn phạm vi sử dụng khóa: Root CA dùng keyCertSign, cRLSign; Server dùng digitalSignature, keyEncipherment kèm EKU = serverAuth (TLS Web Server Authentication).")
    add_bullet(doc, "Subject Alternative Name (SAN): ", "Liệt kê các tên miền (DNS:localhost) và địa chỉ IP (IP:127.0.0.1) hợp lệ của Server. Theo chuẩn RFC 6125 và cơ chế kiểm tra nghiêm ngặt của gRPC/BoringSSL, việc khớp danh tính máy chủ bắt buộc dựa trên SAN thay vì chỉ dựa vào trường Common Name (CN).")

    add_heading(doc, "2.3. Giao thức TLS 1.3 (RFC 8446) và Công cụ OpenSSL", level=3)
    add_body_p(
        doc,
        "TLS 1.3 là phiên bản mới nhất của giao thức bảo mật tầng vận chuyển, loại bỏ hoàn toàn các thuật toán cũ không an toàn (RC4, 3DES, SHA-1, RSA key transport tĩnh) và rút gọn quá trình bắt tay xuống 1-RTT. Điểm nổi bật của TLS 1.3 bao gồm: bắt buộc trao đổi khóa tạm thời (như X25519/ECDHE) mang lại tính bí mật hoàn hảo về phía trước (Perfect Forward Secrecy – PFS); mã hóa toàn bộ phần mở rộng và thông điệp Certificate ngay sau ServerHello (ẩn danh tính chứng chỉ Server trước kẻ nghe lén trên Wireshark); và sử dụng thuật toán mã hóa có xác thực AEAD (như ChaCha20-Poly1305 hoặc AES-GCM).",
    )
    add_body_p(
        doc,
        "OpenSSL (phiên bản thực nghiệm OpenSSL 3.2.1) là bộ công cụ mật mã chuẩn công nghiệp được sử dụng trong đồ án để sinh cặp khóa RSA (openssl genrsa), tạo yêu cầu chứng chỉ CSR (openssl req), ký chứng chỉ X.509v3 kèm extension (openssl x509 -req), xác minh chuỗi tin cậy (openssl verify) và kiểm thử bắt tay TLS trực tiếp tới Flower Server (openssl s_client).",
    )

    # =========================================================================
    # CHƯƠNG II. THIẾT KẾ HỆ THỐNG
    # =========================================================================
    add_heading(doc, "Chương II. THIẾT KẾ HỆ THỐNG", level=1, page_break_before=True)

    add_heading(doc, "1. Kiến trúc tổng thể hệ thống", level=2)
    add_body_p(
        doc,
        "Hệ thống được thiết kế theo mô hình hai tầng tách biệt: Tầng Hạ tầng khóa công khai (PKI offline dùng OpenSSL 3.2.1 để tạo Root CA và phát hành chứng chỉ) và Tầng Huấn luyện Học liên kết (Flower Server và 2 Flower Clients giao tiếp qua kênh gRPC/HTTP2 được bọc bởi TLS 1.3 tại địa chỉ 127.0.0.1:8080). Ngoài ra, một bộ chứng chỉ kiểm thử âm tính (Fake CA và chứng chỉ sai SAN) được thiết kế song song để chứng minh khả năng phòng vệ của hệ thống trước các tình huống giả mạo.",
    )
    add_figure(
        doc,
        "fig1_architecture.png",
        "Hình 1. Kiến trúc hệ thống giao tiếp an toàn trong Flower (Federated Learning) với OpenSSL TLS 1.3.",
        width_inches=5.55,
    )

    add_heading(doc, "2. Thiết kế Hạ tầng khóa công khai (PKI) và Danh mục chứng chỉ", level=2)
    add_body_p(
        doc,
        "Để đảm bảo tính chuẩn mực mật mã học và đáp ứng đầy đủ các kịch bản kiểm thử tích cực lẫn âm tính, hệ thống định nghĩa 4 bộ chứng chỉ X.509v3 như trình bày trong Bảng 1.",
    )
    add_styled_table(
        doc,
        ["Tên tệp chứng chỉ", "Thuật toán & Độ dài", "Đơn vị ký (Issuer)", "Thuộc tính mở rộng (X.509v3)", "Vai trò trong hệ thống"],
        [
            ["certs/ca.crt\n(certs/ca.key)", "RSA 4096-bit\nSHA-256 (10 năm)", "Tự ký\n(Flower-Root-CA)", "CA:TRUE, pathlen:0,\nkeyCertSign, cRLSign", "Root CA tin cậy phân phối cho Server và toàn bộ Client."],
            ["certs/server.crt\n(certs/server.key)", "RSA 2048-bit\nSHA-256 (1 năm)", "Flower-Root-CA\n(ca.crt)", "CA:FALSE, EKU=serverAuth,\nSAN: DNS:localhost, IP:127.0.0.1", "Chứng chỉ chính thức định danh Flower Server ở chế độ TLS."],
            ["certs/fake_ca.crt\n(certs/fake_ca.key)", "RSA 2048-bit\nSHA-256 (1 năm)", "Tự ký\n(Fake-Root-CA)", "CA:TRUE,\nkeyCertSign, cRLSign", "CA giả mạo độc lập dùng cho Test 2a (kiểm thử từ chối MITM)."],
            ["certs/server_bad_san.crt", "RSA 2048-bit\nSHA-256 (1 năm)", "Flower-Root-CA\n(ca.crt)", "CA:FALSE, EKU=serverAuth,\nSAN: DNS:wrong-domain.local", "Do Root CA thật ký nhưng sai SAN, dùng cho Test 2c."],
        ],
        "Bảng 1. Danh mục các chứng chỉ số X.509v3 được sinh và sử dụng trong đồ án.",
        col_widths=[3.2, 2.7, 2.6, 4.0, 4.0],
    )

    add_heading(doc, "3. Luồng bắt tay TLS 1.3 và Xác thực danh tính Server", level=2)
    add_body_p(
        doc,
        "Khi Flower Client khởi tạo kết nối TLS tới Flower Server tại 127.0.0.1:8080, quá trình thiết lập kênh bảo mật diễn ra qua 6 bước như minh họa ở Hình 2. Ngay sau thông điệp ServerHello, hai bên đã có đủ thông tin X25519 để dẫn xuất khóa tạm và mã hóa toàn bộ thông điệp Certificate, CertificateVerify và Finished. Client chỉ cho phép gửi dữ liệu huấn luyện FL khi mọi điều kiện xác thực PKI (chuỗi CA, SAN, EKU, hạn sử dụng, chữ ký RSA-PSS) đều hợp lệ.",
    )
    add_figure(
        doc,
        "fig2_tls13_handshake.png",
        "Hình 2. Quy trình bắt tay TLS 1.3 (1-RTT) và xác thực chứng chỉ X.509v3 trong Flower.",
        width_inches=4.55,
    )

    add_heading(doc, "4. Thiết kế mô hình Học liên kết và Tập dữ liệu thử nghiệm", level=2)
    add_body_p(
        doc,
        "Nhằm tối ưu tốc độ huấn luyện để tập trung phân tích chuyên sâu về an ninh mạng, hệ thống sử dụng mô hình Logistic Regression (scikit-learn) trên tập dữ liệu Iris (150 mẫu, 4 đặc trưng số thực, 3 lớp cân bằng: setosa, versicolor, virginica). Dữ liệu được tách 20% làm tập kiểm thử chung (30 mẫu), 80% còn lại (120 mẫu) được chia đều bằng StratifiedKFold(n_splits=2, random_state=42) cho Client 0 (60 mẫu) và Client 1 (60 mẫu). Cách chia phân tầng đảm bảo mọi client đều sở hữu đủ 3 lớp nhãn, tránh lệch kích thước ma trận tham số coef_ (3×4) và intercept_ (3,) khi tổng hợp FedAvg. Toàn bộ tập dữ liệu đã được xuất thành các tệp CSV trong thư mục dataset/ để phục vụ kiểm chứng.",
    )

    # =========================================================================
    # CHƯƠNG III. TRIỂN KHAI HỆ THỐNG
    # =========================================================================
    add_heading(doc, "Chương III. TRIỂN KHAI HỆ THỐNG", level=1, page_break_before=True)

    add_heading(doc, "1. Môi trường triển khai và Cấu trúc mã nguồn", level=2)
    add_body_p(
        doc,
        "Toàn bộ quá trình lập trình, sinh chứng chỉ, kiểm thử bảo mật và bắt gói tin được triển khai thực tế trên hệ điều hành Windows với cấu hình công cụ chi tiết ở Bảng 2.",
    )
    add_styled_table(
        doc,
        ["Thành phần", "Phiên bản / Cấu hình thực tế", "Mục đích sử dụng"],
        [
            ["Hệ điều hành & IDE", "Windows 64-bit, PowerShell, PyCharm", "Môi trường phát triển và chạy kiểm thử."],
            ["Python & Virtualenv", "Python 3.14.6 (.venv)", "Môi trường thực thi mã nguồn độc lập."],
            ["Flower & gRPC", "flwr 1.46.0, grpcio 1.86.0", "Framework Học liên kết và kênh truyền gRPC/TLS."],
            ["Thư viện Học máy", "scikit-learn 1.10.0, numpy 2.5.5", "Huấn luyện LogisticRegression và xử lý tập Iris."],
            ["OpenSSL", "OpenSSL 3.2.1 (30 Jan 2024)", "Tạo Root CA, ký chứng chỉ X.509v3, verify và s_client."],
            ["Wireshark & Npcap", "Wireshark / TShark 5.0.0 + Npcap Loopback", "Bắt và phân tích gói tin mạng (No-TLS vs TLS 1.3)."],
        ],
        "Bảng 2. Cấu hình môi trường phần mềm và công cụ thực nghiệm.",
        col_widths=[4.0, 5.5, 7.0],
    )

    add_body_p(doc, "Cấu trúc thư mục dự án được tổ chức rõ ràng, có tệp .gitignore loại trừ toàn bộ khóa bí mật (*.key, *.srl) nhằm tuân thủ nguyên tắc an toàn quản lý mã nguồn:")
    add_code_block(
        doc,
        """D:\\IE105\\
├── .gitignore                   # Loại trừ *.key, *.srl, .venv/, __pycache__/
├── requirements.txt             # flwr, scikit-learn, numpy
├── certs/                       # ca.cnf, server.ext, server_bad_san.ext & chứng chỉ
├── dataset/                     # iris_full.csv, client0/1_train.csv, iris_test.csv
├── scripts/
│   ├── generate_certs.ps1/.sh   # Tự động sinh & kiểm chứng PKI bằng OpenSSL 3.2.1
│   ├── run_security_tests.ps1   # Tự động chạy Test 1, Test 2a-2d & Benchmark Test 4
│   └── capture_wireshark.ps1    # Bắt & giải mã gói tin Loopback bằng TShark 5.0.0
├── src/
│   ├── dataset.py / model.py    # Phân hoạch Stratified Iris & LogisticRegression
│   ├── server.py                # Flower Server (--tls, --cert, --key, FedAvg)
│   └── client.py                # Flower Client (--client-id, --tls, --ca-cert)
└── evidence/                    # Log kiểm thử, file .pcapng và 6 hình minh chứng""",
        font_pt=8.5,
    )

    add_heading(doc, "2. Xây dựng PKI và Sinh chứng chỉ số bằng OpenSSL 3.2.1", level=2)
    add_body_p(
        doc,
        "Script scripts/generate_certs.ps1 tự động hóa toàn bộ 5 bước sinh khóa và chứng chỉ. Một lưu ý kỹ thuật quan trọng đã được xử lý là lệnh openssl req -x509 không hỗ trợ cờ -extfile; do đó nhóm định nghĩa tệp cấu hình certs/ca.cnf (chứa section [v3_ca] với basicConstraints = critical, CA:TRUE, pathlen:0) và truyền qua cặp cờ -config certs/ca.cnf -extensions v3_ca. Ở bước ký chứng chỉ Server, tệp certs/server.ext bổ sung đầy đủ extendedKeyUsage = serverAuth và subjectAltName = DNS:localhost, IP:127.0.0.1:",
    )
    add_code_block(
        doc,
        """# 1. Tạo Root CA (RSA 4096-bit, X.509v3 CA:TRUE, pathlen:0)
openssl genrsa -out certs/ca.key 4096
openssl req -x509 -new -nodes -key certs/ca.key -sha256 -days 3650 ^
  -config certs/ca.cnf -extensions v3_ca -out certs/ca.crt

# 2. Tạo Server Private Key (RSA 2048-bit), CSR và ký kèm SAN + EKU
openssl genrsa -out certs/server.key 2048
openssl req -new -key certs/server.key -out certs/server.csr ^
  -subj "/C=VN/ST=HCM/L=ThuDuc/O=UIT-IE105/OU=FlowerServer/CN=localhost"
openssl x509 -req -in certs/server.csr -CA certs/ca.crt -CAkey certs/ca.key ^
  -CAcreateserial -out certs/server.crt -days 365 -sha256 -extfile certs/server.ext

# 3. Kiểm chứng chuỗi tin cậy & độ khớp cặp khóa
openssl verify -CAfile certs/ca.crt certs/server.crt
openssl x509 -in certs/server.crt -pubkey -noout | openssl dgst -sha256
openssl pkey -in certs/server.key -pubout        | openssl dgst -sha256""",
        font_pt=8.8,
    )

    add_heading(doc, "3. Tích hợp TLS vào Flower Server và Flower Client", level=2)
    add_body_p(
        doc,
        "Phía Flower Server (src/server.py) hỗ trợ cờ dòng lệnh --tls để chuyển đổi linh hoạt giữa hai chế độ phục vụ so sánh. Khi --tls được bật, Server kiểm tra sự tồn tại của 3 tệp PEM, đọc dưới dạng bytes và truyền vào tham số certificates của fl.server.start_server(). Đồng thời, cờ --cert và --key cho phép nạp chứng chỉ sai SAN để kiểm thử âm tính:",
    )
    add_code_block(
        doc,
        """# Trích đoạn src/server.py — Nạp chứng chỉ OpenSSL TLS cho Flower Server
certificates = (
    args.ca_cert.read_bytes(),
    args.cert.read_bytes(),
    args.key.read_bytes(),
) if args.tls else None

history = fl.server.start_server(
    server_address=args.address,
    config=fl.server.ServerConfig(num_rounds=args.rounds),
    strategy=strategy,
    certificates=certificates,
)""",
        font_pt=8.8,
    )
    add_body_p(
        doc,
        "Phía Flower Client (src/client.py) nhận cờ --tls và --ca-cert (mặc định certs/ca.crt; nhận giá trị 'none' để kiểm thử dùng System Trust Store). Trong hàm fit() và evaluate(), Client gửi kèm chuỗi đánh dấu client_tag = 'CLIENT_0_SECRET_METRICS_DEMO' nhằm giúp quan sát trực quan sự khác biệt giữa bản rõ và bản mã trên Wireshark:",
    )
    add_code_block(
        doc,
        """# Trích đoạn src/client.py — Xác thực chứng chỉ Server bằng Root CA
root_certificates = (
    None if (not args.tls or args.ca_cert.lower() == "none")
    else Path(args.ca_cert).read_bytes()
)
fl.client.start_client(
    server_address=args.server_address,
    client=client.to_client(),
    root_certificates=root_certificates,
    insecure=(not args.tls),
)""",
        font_pt=8.8,
    )

    add_heading(doc, "4. Thực nghiệm kiểm thử bảo mật và Đánh giá hiệu năng", level=2)

    add_heading(doc, "4.1. Thực nghiệm 1 — Xác minh PKI và Bắt tay TLS 1.3 (openssl s_client)", level=3)
    add_body_p(
        doc,
        "Khi Flower Server hoạt động với cờ --tls tại 127.0.0.1:8080, nhóm chạy lệnh kiểm chứng openssl s_client -connect 127.0.0.1:8080 -servername localhost -CAfile certs/ca.crt. Kết quả ghi nhận (Hình 3) xác nhận chuỗi chứng chỉ hợp lệ ở cả 2 cấp (Flower-Root-CA → CN=localhost), đàm phán thành công giao thức TLSv1.3 với Cipher Suite TLS_CHACHA20_POLY1305_SHA256, khóa tạm X25519 (253 bits), chữ ký RSA-PSS (SHA-256) và kết quả xác minh Verify return code: 0 (ok). Ngoài ra, dòng 'No client certificate CA names sent' xác nhận chính xác đây là cấu hình Server-side TLS (1-way TLS).",
    )
    add_figure(
        doc,
        "fig3_pki_and_sclient.png",
        "Hình 3. Minh chứng OpenSSL 3.2.1: Xác minh chứng chỉ X.509v3 và bắt tay TLS 1.3 (Test 1).",
        width_inches=6.0,
    )

    add_heading(doc, "4.2. Thực nghiệm 2 — 4 kịch bản kiểm thử âm tính (Chống giả mạo & Hạ cấp)", level=3)
    add_body_p(
        doc,
        "Để chứng minh hệ thống thực sự thực thi kiểm tra bảo mật chặt chẽ thay vì chỉ chạy qua hình thức, nhóm chạy tự động 4 kịch bản tấn công và sai cấu hình bằng scripts/run_security_tests.ps1. Kết quả ở Bảng 3 và Hình 4 cho thấy cả 4 ca đều bị ngắt kết nối ngay lập tức với mã thoát lỗi (exit code = 1) và thông báo lý do mật mã chính xác.",
    )
    add_styled_table(
        doc,
        ["Kịch bản", "Cấu hình kiểm thử", "Thông báo lỗi ghi nhận thực tế", "Kết luận"],
        [
            ["Test 2a\n(Sai CA / MITM)", "Server --tls (server.crt)\nClient --ca-cert fake_ca.crt", "StatusCode.UNAVAILABLE: Tls handshake failed (TSI_PROTOCOL_FAILURE): CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate", "ĐẠT — Từ chối CA giả mạo"],
            ["Test 2b\n(Thiếu CA tự ký)", "Server --tls (server.crt)\nClient --ca-cert none (OS Store)", "StatusCode.UNAVAILABLE: CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate", "ĐẠT — Không tin cậy tự động Self-signed CA"],
            ["Test 2c\n(Sai SAN / Hostname)", "Server --cert server_bad_san.crt\n(SAN=wrong-domain.local)\nClient kết nối 127.0.0.1:8080", "StatusCode.UNAVAILABLE: Custom verification check failed with error: UNAUTHENTICATED: Hostname Verification Check failed.", "ĐẠT — Chống mạo danh tên miền dù đúng Root CA"],
            ["Test 2d\n(Hạ cấp Plaintext)", "Server --tls\nClient chạy No-TLS (insecure=True)", "StatusCode.UNAVAILABLE: ipv4:127.0.0.1:8080: End of TCP stream", "ĐẠT — Server từ chối kết nối không mã hóa"],
        ],
        "Bảng 3. Tổng hợp kết quả 4 kịch bản kiểm thử âm tính (chống giả mạo Server và hạ cấp giao thức).",
        col_widths=[2.6, 4.3, 6.4, 3.2],
    )
    add_figure(
        doc,
        "fig4_negative_tests.png",
        "Hình 4. Minh chứng 4 kịch bản kiểm thử âm tính (Test 2a, 2b, 2c, 2d).",
        width_inches=6.0,
    )

    add_heading(doc, "4.3. Thực nghiệm 3 — Bắt và phân tích gói tin bằng Wireshark/TShark 5.0.0", level=3)
    add_body_p(
        doc,
        "Nhóm sử dụng TShark (Wireshark 5.0.0) bắt trực tiếp toàn bộ lưu lượng trên giao diện \\Device\\NPF_Loopback với bộ lọc tcp port 8080 cho cả hai chế độ chạy (3 vòng FL, 2 Clients), thu được hai tệp capture thật: evidence/no_tls_capture.pcapng (22,476 bytes) và evidence/tls_capture.pcapng (34,484 bytes).",
    )
    add_bullet(doc, "Ở chế độ No-TLS (no_tls_capture.pcapng): ", "Khi giải mã cổng 8080 dưới dạng HTTP2 (-d tcp.port==8080,http2), Wireshark hiển thị rõ đường dẫn gRPC POST /flwr.proto.FlowerService/Join và các khung DATA (GRPC/PROTOBUF). Truy vấn lọc frame contains \"CLIENT_0_SECRET_METRICS_DEMO\" trả về 6 gói tin (3 lần fit + 3 lần evaluate). Phân tích Hex/ASCII của gói #81 (173 bytes) cho thấy lộ nguyên văn chuỗi 'Success', 'client_tag', 'CLIENT_0_SECRET_METRICS_DEMO', 'accuracy' cùng giá trị float64 (0.9333).")
    add_bullet(doc, "Ở chế độ TLS 1.3 (tls_capture.pcapng): ", "Khi giải mã cổng 8080 dưới dạng TLS (-d tcp.port==8080,tls), Wireshark hiển thị rõ quy trình bắt tay 1-RTT: gói #33 Client Hello → gói #35 TLSv1.3 Server Hello, Change Cipher Spec, Application Data (đúng chuẩn RFC 8446: gói Certificate cũng được mã hóa ngay trong Application Data) → gói #37 Client Finished → toàn bộ lưu lượng FL sau đó đều là TLSv1.3 Application Data. Truy vấn tìm kiếm chuỗi 'CLIENT_0_SECRET_METRICS_DEMO' trả về 0 gói tin. Phân tích Hex/ASCII gói #98 (195 bytes) chỉ thấy 5 byte header bản ghi TLS (17 03 03 00 92) và phần payload hoàn toàn ngẫu nhiên không thể đọc được.")
    add_figure(
        doc,
        "fig5_wireshark_comparison.png",
        "Hình 5. So sánh phân tích gói tin Wireshark/TShark 5.0.0 giữa chế độ No-TLS và TLS 1.3.",
        width_inches=6.0,
    )

    add_heading(doc, "4.4. Thực nghiệm 4 — Đánh giá độ chính xác và Overhead hiệu năng", level=3)
    add_body_p(
        doc,
        "Để đánh giá tác động của việc bật mã hóa TLS 1.3 lên hiệu năng huấn luyện, nhóm thực hiện đo lặp lại 3 lần độc lập cho mỗi chế độ (5 vòng FedAvg/lần, 2 Clients trên tập Iris). Kết quả chi tiết được tổng hợp tại Bảng 4 và minh họa trực quan ở Hình 6.",
    )
    add_styled_table(
        doc,
        ["Lần chạy", "Chế độ giao tiếp", "Số vòng (Rounds)", "Độ chính xác cuối (Accuracy)", "Thời gian thực thi (giây)"],
        [
            ["Run #1", "No-TLS (Plaintext)", "5", "93.33%", "4.2182"],
            ["Run #1", "TLS 1.3 (OpenSSL)", "5", "93.33%", "4.0468"],
            ["Run #2", "No-TLS (Plaintext)", "5", "93.33%", "4.0082"],
            ["Run #2", "TLS 1.3 (OpenSSL)", "5", "93.33%", "3.9952"],
            ["Run #3", "No-TLS (Plaintext)", "5", "93.33%", "3.9158"],
            ["Run #3", "TLS 1.3 (OpenSSL)", "5", "93.33%", "3.8299"],
            ["Trung bình No-TLS", "No-TLS (Plaintext)", "5", "93.33%", "4.0474 s"],
            ["Trung bình TLS 1.3", "TLS 1.3 (OpenSSL)", "5", "93.33%", "3.9573 s"],
        ],
        "Bảng 4. Kết quả đo hiệu năng và độ chính xác giữa chế độ No-TLS và TLS 1.3 (3 lần × 5 vòng).",
        col_widths=[3.6, 3.8, 2.7, 3.2, 3.2],
    )
    add_figure(
        doc,
        "fig6_benchmark_chart.png",
        "Hình 6. Biểu đồ so sánh thời gian thực thi và độ chính xác mô hình giữa No-TLS và TLS 1.3.",
        width_inches=5.9,
    )
    add_body_p(
        doc,
        "Kết quả cho thấy hai nhận định quan trọng: thứ nhất, độ chính xác mô hình hội tụ đồng nhất ở mức 93.33% (Log Loss = 0.2239) ở cả hai chế độ, khẳng định tầng bảo mật TLS hoạt động hoàn toàn trong suốt đối với thuật toán học máy; thứ hai, thời gian trung bình giữa TLS 1.3 (3.9573 s) và No-TLS (4.0474 s) chênh lệch chỉ -90.1 ms (-2.23%), nhỏ hơn cả dao động tự nhiên của bộ lập lịch tiến trình hệ điều hành. Điều này chứng minh chi phí bắt tay 1-RTT và mã hóa đối xứng ChaCha20-Poly1305 là rất nhỏ, hoàn toàn khả thi cho triển khai thực tế.",
    )

    # =========================================================================
    # CHƯƠNG IV. KẾT LUẬN
    # =========================================================================
    add_heading(doc, "Chương IV. KẾT LUẬN", level=1, page_break_before=True)

    add_heading(doc, "1. Kết quả đạt được và Kinh nghiệm đúc kết", level=2)
    add_body_p(
        doc,
        "Đồ án đã hoàn thành toàn diện các mục tiêu đề ra trong việc xây dựng và kiểm chứng giao tiếp an toàn cho hệ thống Học liên kết Flower bằng OpenSSL:",
    )
    add_bullet(doc, "Xây dựng PKI chuẩn mực bằng OpenSSL 3.2.1: ", "Tạo thành công Self-signed Root CA (RSA 4096, pathlen:0) và cấp chứng chỉ X.509v3 cho Flower Server với đầy đủ SAN và EKU=serverAuth, đi kèm bộ script tự động hóa và kiểm chứng chuỗi tin cậy.")
    add_bullet(doc, "Tích hợp TLS 1.3 thành công vào Flower: ", "Triển khai đầy đủ Flower Server và Client huấn luyện mô hình Logistic Regression trên tập dữ liệu Iris, hỗ trợ chuyển đổi linh hoạt giữa No-TLS và TLS qua tham số dòng lệnh.")
    add_bullet(doc, "Chứng minh thực nghiệm thuyết phục: ", "Xác nhận bắt tay TLS 1.3 (TLS_CHACHA20_POLY1305_SHA256, X25519, RSA-PSS, Verify return code: 0); chứng minh hệ thống chặn đứng cả 4 kịch bản tấn công/sai cấu hình (Fake CA, System Store, Bad SAN, Plaintext downgrade); cung cấp bằng chứng bắt gói tin thật trên Wireshark/TShark 5.0.0 (6 gói lộ plaintext so với 0 gói khi bật TLS); và xác nhận chi phí hiệu năng gần như bằng không.")
    add_body_p(
        doc,
        "Kinh nghiệm kỹ thuật đúc kết: Khi triển khai TLS cho gRPC trong thực tế, việc chỉ điền Common Name (CN) là không đủ mà bắt buộc phải khai báo chính xác SAN khớp với IP/tên miền kết nối; đồng thời cần chú ý hành vi phân giải IPv4/IPv6 (localhost vs 127.0.0.1) trên Windows và quy tắc quản lý khóa bí mật an toàn (.gitignore, không chia sẻ tệp .key).",
    )

    add_heading(doc, "2. Hạn chế và Hướng phát triển trong tương lai", level=2)
    add_body_p(
        doc,
        "Bên cạnh các kết quả đạt được, hệ thống hiện tại vẫn tồn tại một số giới hạn thuộc phạm vi đồ án môn học và mở ra các hướng nâng cấp rõ ràng trong tương lai:",
    )
    add_bullet(doc, "Hạn chế 1 — Mới dừng ở 1-way TLS (Server-side TLS): ", "Client đã xác thực được danh tính Server, nhưng Server chưa xác thực danh tính Client bằng chứng chỉ số nên chưa ngăn được Client lạ tham gia vào mạng lưới FL. Hướng khắc phục: nâng cấp lên Mutual TLS (mTLS) thông qua reverse proxy (Envoy/Nginx) hoặc tùy biến grpc.ssl_server_credentials(require_client_auth=True), hoặc chuyển sang kiến trúc Flower SuperLink/SuperNode tích hợp cơ chế SuperNode Authentication bằng cặp khóa đường cong Elliptic (ECDSA).")
    add_bullet(doc, "Hạn chế 2 — Quản lý vòng đời chứng chỉ: ", "Chưa tích hợp cơ chế thu hồi chứng chỉ (CRL/OCSP) và xoay vòng khóa định kỳ (Key Rotation). Hướng khắc phục: tích hợp trình quản lý PKI tự động như HashiCorp Vault hoặc cert-manager.")
    add_bullet(doc, "Hạn chế 3 — An toàn tầng dữ liệu/mô hình: ", "TLS chỉ bảo vệ dữ liệu trên đường truyền (Data in Transit), chưa chống được máy chủ trung thực nhưng tò mò (Honest-but-Curious Server) hoặc tấn công đầu độc mô hình từ Client hợp lệ. Hướng khắc phục: kết hợp TLS với Differential Privacy (DP) và Secure Aggregation (SecAgg).")

    # =========================================================================
    # NGUỒN THAM KHẢO
    # =========================================================================
    add_heading(doc, "NGUỒN THAM KHẢO", level=1, page_break_before=True)
    refs = [
        "[1] E. Rescorla, \"The Transport Layer Security (TLS) Protocol Version 1.3,\" RFC 8446, IETF, Aug. 2018. https://datatracker.ietf.org/doc/html/rfc8446",
        "[2] D. Cooper et al., \"Internet X.509 Public Key Infrastructure Certificate and Certificate Revocation List (CRL) Profile,\" RFC 5280, IETF, May 2008. https://datatracker.ietf.org/doc/html/rfc5280",
        "[3] Flower Labs, \"Flower Framework Documentation — Enable TLS Connections & Network Communication Reference,\" 2026. https://flower.ai/docs/framework/how-to-enable-tls-connections.html",
        "[4] OpenSSL Software Foundation, \"OpenSSL 3.2 Manual Pages (req, x509, verify, s_client),\" 2024–2026. https://docs.openssl.org/3.2/",
        "[5] H. B. McMahan, E. Moore, D. Ramage, S. Hampson, and B. A. y Arcas, \"Communication-Efficient Learning of Deep Networks from Decentralized Data,\" Proc. AISTATS, 2017.",
        "[6] R. A. Fisher, \"Iris Dataset,\" UCI Machine Learning Repository / scikit-learn Datasets Documentation. https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_iris.html",
        f"[7] Giáo trình và bài giảng môn học {COURSE_NAME} (IE105), Khoa Mạng máy tính và Truyền thông, Trường Đại học Công nghệ Thông tin, ĐHQG-HCM.",
    ]
    for ref in refs:
        p = doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.8)
        p.paragraph_format.line_spacing = 1.22
        r = p.add_run(ref)
        r.font.name = "Times New Roman"
        r.font.size = Pt(11.5)

    doc.save(str(OUTPUT_DOCX))
    print(f"Successfully built Word report: {OUTPUT_DOCX} ({OUTPUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_report()
