"""Build the comprehensive ~50-page IE105 Word report directly from Template_Do_An_Mon_Hoc_VN.docx."""

from __future__ import annotations

import copy
import sys
from pathlib import Path
import docx
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.shared import Cm, Pt

SCRIPTS_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from report_sections.doc_helpers import (
    FONT_VN,
    enable_update_fields_on_open,
    replace_paragraph_text_preserve_format,
    set_member_paragraph,
)
from report_sections.front_matter import append_front_matter
from report_sections.ch1_overview import append_chapter1
from report_sections.ch2_theory import append_chapter2
from report_sections.ch3_design import append_chapter3
from report_sections.ch4_impl_eval import append_chapter4
from report_sections.ch5_conclusion_appendix import append_chapter5_and_appendices

TEMPLATE_PATH = PROJECT_ROOT / "Template_Do_An_Mon_Hoc_VN.docx"
FIG_DIR = PROJECT_ROOT / "evidence" / "figures"
OUTPUT_DOCX = PROJECT_ROOT / "Bao_Cao_Do_An_IE105_Flower_OpenSSL_TLS.docx"

FACULTY_NAME = "KHOA KHOA HỌC VÀ KỸ THUẬT THÔNG TIN"
COURSE_NAME = "Nhập môn bảo đảm An Toàn Thông Tin"
ADVISOR_NAME = "PGS.TS. Nguyễn Tấn Cầm"
GROUP_NUM = "10"
MEMBERS = [
    ("Ngô Gia Thịnh", "24521687", "Trưởng nhóm"),
    ("Võ Đình Tân", "24521588", "Thành viên"),
    ("Châu Phước Thọ", "24521714", "Thành viên"),
    ("Trần Minh Thuận", "24521746", "Thành viên"),
]


def build_report() -> None:
    doc = docx.Document(str(TEMPLATE_PATH))
    enable_update_fields_on_open(doc)

    # Configure TOC styles: TOC 1 (Chapters & major sections) UPPERCASE + BOLD;
    # TOC 2 / TOC 3 regular and compact so the 3-level TOC fits cleanly on P02-P03.
    for style in doc.styles:
        sname = style.name.lower()
        if sname == "toc 1":
            style.font.name = FONT_VN
            style.font.bold = True
            style.font.all_caps = True
            style.paragraph_format.space_before = Pt(2.5)
            style.paragraph_format.space_after = Pt(1.5)
            style.paragraph_format.line_spacing = 1.05
        elif sname in ("toc 2", "toc 3"):
            style.font.name = FONT_VN
            style.font.bold = False
            style.paragraph_format.space_before = Pt(0.5)
            style.paragraph_format.space_after = Pt(1.2)
            style.paragraph_format.line_spacing = 1.04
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
                    p.runs[0].font.name = FONT_VN
                    p.runs[0].font.size = Pt(11)
                    for r in p.runs[1:]:
                        r.text = ""
                else:
                    r = p.add_run(new_hdr)
                    r.font.name = FONT_VN
                    r.font.size = Pt(11)

    # 1. Update cover page placeholders & Faculty name (preserve all UIT cover formatting)
    for p in doc.paragraphs[:18]:
        replace_paragraph_text_preserve_format(
            p,
            "KHOA MẠNG MÁY TÍNH VÀ TRUYỀN THÔNG",
            FACULTY_NAME,
        )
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

    # 3. Append all modular report sections
    append_front_matter(doc)
    append_chapter1(doc)
    append_chapter2(doc, FIG_DIR)
    append_chapter3(doc, FIG_DIR)
    append_chapter4(doc, FIG_DIR, PROJECT_ROOT)
    append_chapter5_and_appendices(doc, FIG_DIR, PROJECT_ROOT)

    doc.save(str(OUTPUT_DOCX))
    print(f"Report generated successfully: {OUTPUT_DOCX} ({OUTPUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_report()
