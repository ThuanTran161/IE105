"""Shared DOCX styling and formatting helpers preserving UIT Template_Do_An_Mon_Hoc_VN.docx."""

from __future__ import annotations

import re
from pathlib import Path
import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

FONT_VN = "Times New Roman"
FONT_MATH = "Cambria Math"
NAVY_HEX = "1E3A8A"
NAVY_RGB = RGBColor(0x1E, 0x3A, 0x8A)
DARK_RGB = RGBColor(0x0F, 0x17, 0x2A)
SLATE_RGB = RGBColor(0x33, 0x41, 0x55)

# Mathematical symbols that need Cambria Math across all OOXML font slots so Word
# never falls back to an unrelated complex-script/Arabic glyph (e.g. U+2208 '∈').
MATH_SYMBOL_CHARS = set("∈∉∑Σ≡≟⊥≠≈≤≥→←↔−φ⊕∀∃∞∈")
_MATH_SPLIT_RE = re.compile(r"([∈∉∑Σ≡≟⊥≠≈≤≥→←↔−φ⊕∀∃∞]+)")
_SUB_SUP_RE = re.compile(r"(_\{[^}]+\}|\^\{[^}]+\})")


def set_run_font(run, font_name: str) -> None:
    """Force all four OOXML font slots (ascii, hAnsi, eastAsia, cs) to font_name."""
    run.font.name = font_name
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
        rFonts.set(qn(f"w:{attr}"), font_name)


def add_safe_runs(
    p,
    text: str,
    font_pt: float,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor | None = None,
    parse_sub_sup: bool = False,
) -> None:
    """Append runs with clean math-symbol font routing and optional _{sub}/^{sup} markup."""
    clean = text.replace("\ufeff", "")
    tokens = _SUB_SUP_RE.split(clean) if parse_sub_sup else [clean]
    for tok in tokens:
        if not tok:
            continue
        is_sub = False
        is_sup = False
        content = tok
        if parse_sub_sup and tok.startswith("_{") and tok.endswith("}"):
            is_sub = True
            content = tok[2:-1]
        elif parse_sub_sup and tok.startswith("^{") and tok.endswith("}"):
            is_sup = True
            content = tok[2:-1]

        for chunk in _MATH_SPLIT_RE.split(content):
            if not chunk:
                continue
            r = p.add_run(chunk)
            use_math = chunk[0] in MATH_SYMBOL_CHARS
            set_run_font(r, FONT_MATH if use_math else FONT_VN)
            r.font.size = Pt(font_pt)
            r.bold = bold
            r.italic = italic
            if color is not None:
                r.font.color.rgb = color
            if is_sub:
                r.font.subscript = True
            if is_sup:
                r.font.superscript = True


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=50, bottom=50, left=90, right=90) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1", sz="4") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def prevent_row_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def enable_update_fields_on_open(doc: docx.Document) -> None:
    settings = doc.settings.element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    settings.append(update_fields)


def replace_paragraph_text_preserve_format(paragraph, old: str, new: str) -> bool:
    if old not in paragraph.text:
        return False
    full_text = paragraph.text.replace(old, new)
    if not paragraph.runs:
        paragraph.text = full_text
        return True
    paragraph.runs[0].text = full_text
    for run in paragraph.runs[1:]:
        run.text = ""
    return True


def set_member_paragraph(paragraph, name: str, mssv: str, role: str) -> None:
    """Format cover-page member lines cleanly aligned in 3 columns."""
    paragraph.paragraph_format.tab_stops.clear_all()
    paragraph.paragraph_format.tab_stops.add_tab_stop(Cm(7.5), WD_TAB_ALIGNMENT.LEFT)
    paragraph.paragraph_format.tab_stops.add_tab_stop(Cm(11.3), WD_TAB_ALIGNMENT.LEFT)
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(2)
    text = f"{name}\t{mssv}\t{role}"
    if paragraph.runs:
        paragraph.runs[0].text = text
        set_run_font(paragraph.runs[0], FONT_VN)
        paragraph.runs[0].font.size = Pt(13)
        for r in paragraph.runs[1:]:
            r.text = ""
    else:
        r = paragraph.add_run(text)
        set_run_font(r, FONT_VN)
        r.font.size = Pt(13)


def add_heading(doc: docx.Document, text: str, level: int = 1, page_break_before: bool = False) -> None:
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.space_before = Pt(0 if page_break_before else (7.5 if level == 1 else (6.5 if level == 2 else 4.5)))
    p.paragraph_format.space_after = Pt(3.5 if level == 1 else 2.5)
    p.paragraph_format.keep_with_next = True
    if page_break_before:
        p.paragraph_format.page_break_before = True
    r = p.add_run(text)
    set_run_font(r, FONT_VN)


def add_body_p(
    doc: docx.Document,
    text: str,
    bold_prefix: str = "",
    space_after: float = 3.8,
    first_line_indent_cm: float = 0.0,
    parse_sub_sup: bool = False,
) -> None:
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.13
    if first_line_indent_cm:
        p.paragraph_format.first_line_indent = Cm(first_line_indent_cm)
    if bold_prefix:
        add_safe_runs(p, bold_prefix, font_pt=11.5, bold=True, parse_sub_sup=parse_sub_sup)
    add_safe_runs(p, text, font_pt=11.5, bold=False, parse_sub_sup=parse_sub_sup)


def add_bullet(
    doc: docx.Document,
    bold_prefix: str,
    text: str,
    space_after: float = 2.5,
    parse_sub_sup: bool = False,
) -> None:
    p = doc.add_paragraph(style="List Paragraph")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.12
    p.paragraph_format.left_indent = Cm(0.75)
    r_dot = p.add_run("• ")
    r_dot.bold = True
    set_run_font(r_dot, FONT_VN)
    r_dot.font.size = Pt(11.5)
    if bold_prefix:
        add_safe_runs(p, bold_prefix, font_pt=11.5, bold=True, parse_sub_sup=parse_sub_sup)
    add_safe_runs(p, text, font_pt=11.5, bold=False, parse_sub_sup=parse_sub_sup)


def add_callout_box(doc: docx.Document, title: str, text: str, fill_hex: str = "EFF6FF", border_hex: str = "2563EB") -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    prevent_row_split(tbl.rows[0])
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, fill_hex)
    set_cell_margins(cell, top=65, bottom=65, left=125, right=125)
    set_table_borders(tbl, color=border_hex, sz="8")
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.13
    add_safe_runs(p, f"{title}: ", font_pt=10.8, bold=True, color=NAVY_RGB)
    add_safe_runs(p, text, font_pt=10.8, bold=False, color=DARK_RGB)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(2.5)


def add_formula_box(doc: docx.Document, formula_lines: list[str], note: str = "") -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    prevent_row_split(tbl.rows[0])
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, "F8FAFC")
    set_cell_margins(cell, top=55, bottom=55, left=125, right=125)
    set_table_borders(tbl, color="94A3B8", sz="4")
    for idx, line in enumerate(formula_lines):
        p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2.0 if idx < len(formula_lines) - 1 else 0)
        p.paragraph_format.line_spacing = 1.15
        add_safe_runs(p, line, font_pt=11.0, bold=True, color=DARK_RGB, parse_sub_sup=True)
    if note:
        pn = cell.add_paragraph()
        pn.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pn.paragraph_format.space_before = Pt(2.5)
        pn.paragraph_format.space_after = Pt(0)
        add_safe_runs(pn, note, font_pt=9.8, italic=True, color=SLATE_RGB, parse_sub_sup=True)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(2.5)


def add_code_block(doc: docx.Document, code: str, title: str = "", font_pt: float = 7.8) -> None:
    if title:
        pt = doc.add_paragraph(style="Normal")
        pt.paragraph_format.space_before = Pt(2.5)
        pt.paragraph_format.space_after = Pt(1.5)
        pt.paragraph_format.keep_with_next = True
        rt = pt.add_run(title)
        rt.bold = True
        rt.italic = True
        set_run_font(rt, FONT_VN)
        rt.font.size = Pt(10.5)
        rt.font.color.rgb = NAVY_RGB

    # Clean shaded paragraph block (zero table pagination issues in Word PDF export!)
    lines = code.replace("\ufeff", "").strip("\n").splitlines()
    for idx, line in enumerate(lines):
        p = doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Cm(0.3)
        p.paragraph_format.right_indent = Cm(0.3)
        p.paragraph_format.space_before = Pt(3 if idx == 0 else 0)
        p.paragraph_format.space_after = Pt(3 if idx == len(lines) - 1 else 0)
        p.paragraph_format.line_spacing = 1.04
        pPr = p._p.get_or_add_pPr()
        pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F1F5F9"/>'))
        if idx == 0:
            pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:top w:val="single" w:sz="4" w:space="2" w:color="CBD5E1"/><w:left w:val="single" w:sz="12" w:space="6" w:color="1E3A8A"/><w:right w:val="single" w:sz="4" w:space="4" w:color="CBD5E1"/></w:pBdr>'))
        elif idx == len(lines) - 1:
            pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="2" w:color="CBD5E1"/><w:left w:val="single" w:sz="12" w:space="6" w:color="1E3A8A"/><w:right w:val="single" w:sz="4" w:space="4" w:color="CBD5E1"/></w:pBdr>'))
        else:
            pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="12" w:space="6" w:color="1E3A8A"/><w:right w:val="single" w:sz="4" w:space="4" w:color="CBD5E1"/></w:pBdr>'))
        r = p.add_run(line if line else " ")
        set_run_font(r, "Consolas")
        r.font.size = Pt(font_pt)
        r.font.color.rgb = DARK_RGB

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(2)


def add_styled_table(
    doc: docx.Document,
    headers: list[str],
    rows: list[list[str]],
    caption: str,
    col_widths: list[float] | None = None,
    font_pt: float = 9.5,
) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="CBD5E1", sz="4")

    hdr_row = tbl.rows[0]
    prevent_row_split(hdr_row)
    # Note: Do NOT add w:tblHeader so split tables flow continuously across pages
    # without repeating a duplicate header banner on the following page.

    for j, text in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, NAVY_HEX)
        set_cell_margins(cell, top=50, bottom=50, left=75, right=75)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        add_safe_runs(p, text, font_pt=font_pt + 0.3, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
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
            set_cell_margins(cell, top=40, bottom=40, left=75, right=75)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            add_safe_runs(p, val, font_pt=font_pt, bold=(j == 0))
            if col_widths:
                cell.width = Cm(col_widths[j])

    cap = doc.add_paragraph(style="Caption")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(2.5)
    cap.paragraph_format.space_after = Pt(5.5)
    rc = cap.add_run(caption)
    rc.italic = True
    rc.bold = True
    set_run_font(rc, FONT_VN)
    rc.font.size = Pt(10.5)


def add_figure(doc: docx.Document, img_path: Path, caption: str, width_inches: float = 5.45) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3.5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(img_path), width=Inches(min(width_inches, 5.45)))

    cap = doc.add_paragraph(style="Caption")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(2)
    cap.paragraph_format.space_after = Pt(5.5)
    rc = cap.add_run(caption)
    rc.italic = True
    rc.bold = True
    set_run_font(rc, FONT_VN)
    rc.font.size = Pt(10.5)
