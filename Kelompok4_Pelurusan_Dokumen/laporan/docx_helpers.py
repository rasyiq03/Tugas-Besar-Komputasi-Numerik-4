"""Pembantu penyusunan laporan .docx sesuai 03_Format_dan_Kerangka_Laporan.md.

A4; margin kiri 4 / kanan 3 / atas 3 / bawah 3 cm; Times New Roman 12; spasi 1,5;
nomor halaman: romawi kecil di tengah-bawah (bagian awal), angka Arab di kanan-atas
(bab utama; halaman pertama tiap bab di tengah-bawah).
"""

from __future__ import annotations

import os
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["mathtext.fontset"] = "stix"
plt.rcParams["font.family"] = "STIXGeneral"
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Times New Roman"
MONO = "Consolas"
TEXT_W_CM = 14.0


# --------------------------------------------------------------------------- dasar
def set_run_font(run, name=FONT, size=None, bold=None, italic=None, color=None):
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), name)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor(*color)


def style_font(style, name=FONT, size=12, bold=None, italic=None, color=(0, 0, 0)):
    style.font.name = name
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), name)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if italic is not None:
        style.font.italic = italic
    style.font.color.rgb = RGBColor(*color)


def new_document(update_on_open=False):
    doc = Document()
    st = doc.styles
    style_font(st["Normal"], size=12)
    pf = st["Normal"].paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(0)
    pf.space_before = Pt(0)
    for name, size, bold, ital, align in (("Heading 1", 14, True, False, WD_ALIGN_PARAGRAPH.CENTER),
                                          ("Heading 2", 12, True, False, WD_ALIGN_PARAGRAPH.LEFT),
                                          ("Heading 3", 12, True, True, WD_ALIGN_PARAGRAPH.LEFT)):
        s = st[name]
        style_font(s, size=size, bold=bold, italic=ital)
        s.paragraph_format.alignment = align
        s.paragraph_format.space_before = Pt(18 if name == "Heading 1" else 10)
        s.paragraph_format.space_after = Pt(10 if name == "Heading 1" else 4)
        s.paragraph_format.line_spacing = 1.5
        s.paragraph_format.keep_with_next = True
    cap = st["Caption"]
    style_font(cap, size=11, bold=False, italic=False)
    cap.paragraph_format.line_spacing = 1.0
    cap.paragraph_format.space_before = Pt(4)
    cap.paragraph_format.space_after = Pt(8)
    cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sec = doc.sections[0]
    page_setup(sec)
    # perbarui field (daftar isi) saat dibuka
    if update_on_open:                      # Word akan bertanya "perbarui field?" saat dibuka
        settings = doc.settings.element
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)
    return doc


def page_setup(sec):
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin, sec.right_margin = Cm(4), Cm(3)
    sec.top_margin, sec.bottom_margin = Cm(3), Cm(3)
    sec.header_distance = sec.footer_distance = Cm(1.5)


# --------------------------------------------------------------------------- teks
_TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|_\{.+?\}|\^\{.+?\}|`.+?`)")


def add_runs(p, text, size=None, bold=None, italic=None, font=FONT):
    """Markup mini: **tebal**, *miring*, _{subskrip}, ^{superskrip}, `kode`."""
    for part in _TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2])
            set_run_font(r, font, size, True, italic)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            r = p.add_run(part[1:-1])
            set_run_font(r, font, size, bold, True)
        elif part.startswith("_{"):
            r = p.add_run(part[2:-1])
            set_run_font(r, font, size, bold, italic)
            r.font.subscript = True
        elif part.startswith("^{"):
            r = p.add_run(part[2:-1])
            set_run_font(r, font, size, bold, italic)
            r.font.superscript = True
        elif part.startswith("`"):
            r = p.add_run(part[1:-1])
            set_run_font(r, MONO, (size or 12) - 1.5, bold, italic)
        else:
            r = p.add_run(part)
            set_run_font(r, font, size, bold, italic)
    return p


def body(doc, text, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, keep_next=False):
    p = doc.add_paragraph()
    p.alignment = align
    if indent:
        p.paragraph_format.first_line_indent = Cm(1.0)
    p.paragraph_format.keep_with_next = keep_next
    add_runs(p, text)
    return p


def bullets(doc, items, numbered=False):
    for i, t in enumerate(items, 1):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        add_runs(p, (f"{i}. " if numbered else "•  ") + t)


def heading(doc, text, level=1):
    return doc.add_heading(text, level=level)


def page_break(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# --------------------------------------------------------------------------- field
def _fld(run_parent, kind, text=None, instr=None, dirty=False):
    r = run_parent.add_run()
    if kind in ("begin", "separate", "end"):
        fc = OxmlElement("w:fldChar")
        fc.set(qn("w:fldCharType"), kind)
        if dirty and kind == "begin":
            fc.set(qn("w:dirty"), "true")
        r._r.append(fc)
    elif kind == "instr":
        it = OxmlElement("w:instrText")
        it.set(qn("xml:space"), "preserve")
        it.text = instr
        r._r.append(it)
    return r


def add_field(p, instr, cached="1", size=None):
    _fld(p, "begin")
    _fld(p, "instr", instr=instr)
    _fld(p, "separate")
    r = p.add_run(cached)
    set_run_font(r, size=size)
    _fld(p, "end")


def add_toc(doc, instr, entries, size=12):
    """Field TOC dengan hasil sementara (entries) yang meliputi beberapa paragraf."""
    first = True
    for i, e in enumerate(entries):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(3)
        if first:
            _fld(p, "begin", dirty=True)
            _fld(p, "instr", instr=instr)
            _fld(p, "separate")
            first = False
        r = p.add_run(e)
        set_run_font(r, size=size)
        if i == len(entries) - 1:
            _fld(p, "end")


# --------------------------------------------------------------------------- bagian & nomor halaman
def _set_pgnum(sec, fmt=None, start=None):
    sp = sec._sectPr
    for old in sp.findall(qn("w:pgNumType")):
        sp.remove(old)
    pg = OxmlElement("w:pgNumType")
    if fmt:
        pg.set(qn("w:fmt"), fmt)
    if start is not None:
        pg.set(qn("w:start"), str(start))
    sp.insert_element_before(pg, "w:cols", "w:formProt", "w:vAlign", "w:noEndnote", "w:titlePg", "w:textDirection",
                             "w:bidi", "w:rtlGutter", "w:docGrid", "w:printerSettings", "w:sectPrChange")


def _clear(hf):
    hf.is_linked_to_previous = False
    for p in hf.paragraphs:
        for r in list(p.runs):
            r._r.getparent().remove(r._r)


def _page_field_par(hf, align):
    _clear(hf)
    p = hf.paragraphs[0]
    p.alignment = align
    add_field(p, "PAGE", "1", size=12)


def configure_section(sec, kind, first_page_special=False, restart=False):
    """kind: 'cover' (tanpa nomor) | 'front' (romawi, tengah-bawah) | 'main' (Arab, kanan-atas)."""
    page_setup(sec)
    sec.different_first_page_header_footer = bool(first_page_special or kind == "cover")
    for hf in (sec.header, sec.footer, sec.first_page_header, sec.first_page_footer):
        _clear(hf)
    if kind == "cover":
        _set_pgnum(sec, "lowerRoman", 1)
    elif kind == "front":
        _page_field_par(sec.footer, WD_ALIGN_PARAGRAPH.CENTER)
        _set_pgnum(sec, "lowerRoman", 1 if restart else None)
        if first_page_special:
            _page_field_par(sec.first_page_footer, WD_ALIGN_PARAGRAPH.CENTER)
    elif kind == "main":
        _page_field_par(sec.header, WD_ALIGN_PARAGRAPH.RIGHT)           # kanan-atas
        _set_pgnum(sec, "decimal", 1 if restart else None)
        if first_page_special:                                          # halaman judul bab: tengah-bawah
            _page_field_par(sec.first_page_footer, WD_ALIGN_PARAGRAPH.CENTER)


def new_section(doc, kind, first_page_special=False, restart=False):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section(sec, kind, first_page_special, restart)
    return sec


# --------------------------------------------------------------------------- gambar, tabel, persamaan
class Counter:
    def __init__(self):
        self.chapter = 0
        self.fig = 0
        self.tab = 0
        self.eq = 0
        self.fig_list = []
        self.tab_list = []

    def new_chapter(self, n):
        self.chapter, self.fig, self.tab, self.eq = n, 0, 0, 0


def caption(doc, cnt, kind, text):
    """Caption berbasis field SEQ agar dapat dihimpun menjadi Daftar Gambar / Daftar Tabel."""
    plain = re.sub(r"[_^]\{(.*?)\}", lambda m: m.group(1), text)
    if kind == "Gambar":
        cnt.fig += 1
        num = cnt.fig
        cnt.fig_list.append(f"Gambar {cnt.chapter}.{num}  {plain}")
    else:
        cnt.tab += 1
        num = cnt.tab
        cnt.tab_list.append(f"Tabel {cnt.chapter}.{num}  {plain}")
    p = doc.add_paragraph(style="Caption")
    p.paragraph_format.keep_with_next = (kind == "Tabel")
    r = p.add_run(f"{kind} {cnt.chapter}.")
    set_run_font(r, size=11, bold=True)
    add_field(p, f"SEQ {kind} \\* ARABIC \\s 1", str(num), size=11)
    for r in p.runs[-1:]:
        r.font.bold = True
    add_runs(p, f"  {text}", size=11)
    return p


def figure(doc, cnt, path, text, width_cm=13.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.line_spacing = 1.0
    p.add_run().add_picture(path, width=Cm(width_cm))
    caption(doc, cnt, "Gambar", text)


def _shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hex_fill)
    tcPr.append(sh)


def table(doc, cnt, caption_text, header, rows, widths_cm=None, size=10, align_num=True, note=None):
    caption(doc, cnt, "Tabel", caption_text)
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(header):
        c = t.rows[0].cells[j]
        c.text = ""
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.0
        add_runs(p, h, size=size, bold=True)
        _shade(c, "E7E6E6")
    for i, row in enumerate(rows, 1):
        for j, v in enumerate(row):
            c = t.rows[i].cells[j]
            c.text = ""
            p = c.paragraphs[0]
            p.paragraph_format.line_spacing = 1.0
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (align_num and j > 0) else WD_ALIGN_PARAGRAPH.LEFT
            add_runs(p, str(v), size=size)
    # tepi atas & judul berulang bila tabel pecah halaman
    trPr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    trPr.append(th)
    for row in t.rows:
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit")
        cs.set(qn("w:val"), "true")
        trPr.append(cs)
    if widths_cm:
        t.autofit = False
        for row in t.rows:
            for j, w in enumerate(widths_cm):
                row.cells[j].width = Cm(w)
    if note:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(3)
        add_runs(p, note, size=10, italic=True)
    sp = doc.add_paragraph()
    sp.paragraph_format.line_spacing = 0.6
    return t


def _para_shade(p, fill="F5F5F5"):
    pPr = p._p.get_or_add_pPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), fill)
    pPr.insert_element_before(sh, "w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap", "w:overflowPunct",
                              "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd",
                              "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing", "w:mirrorIndents",
                              "w:suppressOverlap", "w:jc", "w:textDirection", "w:textAlignment",
                              "w:textboxTightWrap", "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr",
                              "w:pPrChange")


def code_block(doc, code, size=8.5):
    """Blok kode: paragraf berlatar abu muda, monospasi, 1 spasi. Spasi awal (indentasi) dijaga
    dengan NBSP; spasi lain biasa agar baris panjang dapat terlipat."""
    NBSP = chr(160)
    for ln in code.rstrip(chr(10)).split(chr(10)):
        lead = len(ln) - len(ln.lstrip(" "))
        txt = NBSP * lead + ln.lstrip(" ")
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.0
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        pf.left_indent = Cm(0.3)
        pf.right_indent = Cm(0.1)
        pf.widow_control = False
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _para_shade(p)
        r = p.add_run(txt if txt.strip(NBSP) else NBSP)
        set_run_font(r, MONO, size)
    sp = doc.add_paragraph()
    sp.paragraph_format.line_spacing = 0.6



def equation(doc, cnt, png_path, scale=1.0):
    """Persamaan sebagai gambar di tengah, nomor (bab.n) rata kanan."""
    cnt.eq += 1
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    ts = p.paragraph_format.tab_stops
    ts.add_tab_stop(Cm(TEXT_W_CM / 2), WD_TAB_ALIGNMENT.CENTER)
    ts.add_tab_stop(Cm(TEXT_W_CM), WD_TAB_ALIGNMENT.RIGHT)
    from PIL import Image
    with Image.open(png_path) as im:
        wpx, _ = im.size
        dpi = im.info.get("dpi", (300, 300))[0] or 300
    width_cm = min(TEXT_W_CM - 2.0, wpx / dpi * 2.54 * scale)
    p.add_run("\t")
    p.add_run().add_picture(png_path, width=Cm(width_cm))
    r = p.add_run(f"\t({cnt.chapter}.{cnt.eq})")
    set_run_font(r)
    return p


# --------------------------------------------------------------------------- render persamaan
def render_math(latex, path, fontsize=14, dpi=300):
    fig = plt.figure(figsize=(0.1, 0.1))
    fig.text(0, 0, f"${latex}$", fontsize=fontsize)
    fig.savefig(path, dpi=dpi, bbox_inches="tight", pad_inches=0.04, transparent=True)
    plt.close(fig)
    return path


def render_blocks(blocks, path, fontsize=12, dpi=300, row_gap=1.55, col_gap=0.9):
    """Susun persamaan bermatriks: blocks = [str | ('M', [[sel,...],...])] dari kiri ke kanan.

    Sel & teks ditulis sebagai mathtext (tanpa tanda $). Matriks diberi kurung siku.
    """
    fig = plt.figure(figsize=(12, 6), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    ax.set_xlim(0, 12)                      # satuan data = inci
    ax.set_ylim(0, 6)
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    lh = fontsize / 72 * row_gap            # tinggi baris (inci)
    x = 0.1
    ymid = 3.0

    def width_of(t):
        bb = t.get_window_extent(rend)
        return bb.width / fig.dpi, bb.height / fig.dpi

    for b in blocks:
        if isinstance(b, str):
            t = ax.text(x, ymid, f"${b}$", fontsize=fontsize, va="center", ha="left")
            w, h = width_of(t)
            x += w + col_gap * fontsize / 72 * 0.5
        else:
            cells = b[1]
            nr, nc = len(cells), len(cells[0])
            # lebar tiap kolom
            texts = [[ax.text(0, 0, f"${c}$", fontsize=fontsize) for c in row] for row in cells]
            colw = [max(width_of(texts[i][j])[0] for i in range(nr)) for j in range(nc)]
            for row in texts:
                for tt in row:
                    tt.remove()
            gap = col_gap * fontsize / 72
            total_w = sum(colw) + gap * (nc - 1)
            x0 = x + 0.12
            top = ymid + lh * (nr - 1) / 2
            for i in range(nr):
                cx = x0
                for j in range(nc):
                    ax.text(cx + colw[j] / 2, top - i * lh, f"${cells[i][j]}$", fontsize=fontsize,
                            va="center", ha="center")
                    cx += colw[j] + gap
            hgt = lh * nr / 2 + 0.03
            xl, xr = x + 0.03, x0 + total_w + 0.09
            for xe, sgn in ((xl, 1), (xr, -1)):
                ax.plot([xe + sgn * 0.05, xe, xe, xe + sgn * 0.05], [ymid + hgt, ymid + hgt, ymid - hgt, ymid - hgt],
                        color="black", lw=0.9)
            x = xr + 0.12
    from matplotlib.transforms import Bbox
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    boxes = [a.get_window_extent(rend) for a in ax.texts + ax.lines]
    bb = Bbox.union(boxes).transformed(fig.dpi_scale_trans.inverted())
    bb = Bbox.from_extents(bb.x0 - 0.05, bb.y0 - 0.05, bb.x1 + 0.05, bb.y1 + 0.05)
    fig.savefig(path, dpi=dpi, bbox_inches=bb, transparent=True)
    plt.close(fig)
    return path
