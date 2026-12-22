"""
Shared Visual Theme, 12-Column Swiss Academic Grid & Native python-pptx Helpers.
Single visual source of truth for both Antigravity (P01-P05, P13-P15) and
Codex gpt-6.3-astra (P06-P12 & 7 custom 300-dpi charts).

All layout coordinates are in INCHES; font sizes in PT; columns 1-based (1..12).
"""

from pathlib import Path
from typing import Iterable, Optional, Sequence, Tuple

from PIL import Image
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

# =============================================================================
# 1. CANVAS & 12-COLUMN GRID (INCHES)
# =============================================================================
CANVAS_W = 13.333333
CANVAS_H = 7.5
TOTAL_PAGES = 15

MARGIN_X = 0.55
GUTTER = 0.18
CONTENT_W = CANVAS_W - 2 * MARGIN_X  # 12.233333 in
COL_W = (CONTENT_W - 11 * GUTTER) / 12.0  # ~0.854444 in

# Vertical layout zones (inches)
Y_BREADCRUMB = 0.20
Y_TITLE = 0.46
Y_SUBTITLE = 0.99
Y_HEADER_RULE = 1.38
Y_CONTENT_TOP = 1.54
Y_CONTENT_BOT = 6.82
Y_FOOTER_RULE = 6.92
Y_FOOTER_TEXT = 6.98


def grid_box(col: int, span: int, y: float, h: float) -> Tuple[float, float, float, float]:
    """Return (left_in, top_in, width_in, height_in) for 1-based column & span."""
    if not (1 <= col <= 12) or not (1 <= span <= 12) or (col + span - 1 > 12):
        raise ValueError(f"Invalid grid range: col={col}, span={span}")
    x = MARGIN_X + (col - 1) * (COL_W + GUTTER)
    w = span * COL_W + (span - 1) * GUTTER
    return (x, y, w, h)


# =============================================================================
# 2. SEMANTIC COLOR SYSTEM (STRICTLY FIXED ACROSS SLIDES & CHARTS)
# =============================================================================
HEX = {
    "navy_dark": "#0F1E3A",      # P01 cover background
    "navy": "#1B365D",           # Titles & primary structural headings
    "cobalt": "#2563EB",         # Fast spectrum, RSVD highlight, positive verdict
    "cobalt_light": "#EFF6FF",   # Subtle positive highlight fill
    "cobalt_mid": "#93C5FD",     # Dark-bg accent blue
    "vermilion": "#C8431C",      # Slow spectrum, 82.40 deg climax, caution
    "vermilion_light": "#FEF2F2",# Subtle caution highlight fill
    "vermilion_soft": "#FCA5A5", # Dark-bg accent red/orange
    "teal": "#0D9488",           # Clear Gap spectrum curve & large badges
    "teal_dark": "#0F766E",      # High-contrast small teal text
    "teal_light": "#F0FDFA",     # Subtle teal callout tint
    "bg_light": "#F7F9FC",       # Main light academic canvas (P02-P15)
    "white": "#FFFFFF",          # Clean table/card surface
    "ink": "#141820",            # High-contrast numbers & bold headings
    "body": "#334155",           # Body text
    "muted": "#64748B",          # Secondary captions, ticks, footers
    "border": "#DCE3EC",         # Table rules, subtle hairlines
    "border_strong": "#1B365D",  # Academic three-line table top/bottom rules
    "exact_gray": "#64748B",     # Exact SVD benchmark line/marker
    "surface_tint": "#EDF2F7",   # Subtle neutral band / code background
}


def rgb(key: str) -> RGBColor:
    h = HEX[key].lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# =============================================================================
# 3. TYPOGRAPHY (CLASSROOM PROJECTOR SAFE)
# =============================================================================
FONTS = {
    "cn": "Microsoft YaHei UI",
    "en": "Arial",
    "math": "Cambria Math",
    "mono": "Consolas",
}

FONT_SIZES = {
    "cover_title": 38,
    "cover_sub": 18,
    "title": 26,
    "subtitle": 15.5,
    "section_head": 17,
    "body": 15.5,
    "body_sm": 13.5,
    "table_head": 13.5,
    "table_cell": 13.5,
    "kpi_hero": 44,
    "kpi_mid": 30,
    "formula": 18,
    "breadcrumb": 11,
    "footer": 10.5,
}


# =============================================================================
# 4. LOW-LEVEL XML / CELL STYLING HELPERS
# =============================================================================
def _set_cell_border(cell, side: str, color_hex: Optional[str], width_pt: float = 0.75):
    """Set or remove border on one side ('top','bottom','left','right') of a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    tag_map = {"left": "a:lnL", "right": "a:lnR", "top": "a:lnT", "bottom": "a:lnB"}
    tag = qn(tag_map[side])
    existing = tcPr.find(tag)
    if existing is not None:
        tcPr.remove(existing)
    ln = OxmlElement(tag_map[side])
    if color_hex is None:
        ln.append(OxmlElement("a:noFill"))
    else:
        ln.set("w", str(int(width_pt * 12700)))
        ln.set("cap", "flat")
        ln.set("cmpd", "sng")
        ln.set("algn", "ctr")
        solid = OxmlElement("a:solidFill")
        srgb = OxmlElement("a:srgbClr")
        srgb.set("val", color_hex.lstrip("#"))
        solid.append(srgb)
        ln.append(solid)
    tcPr.append(ln)


def set_slide_bg(slide, color_key: str):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb(color_key)


def add_line(
    slide,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color_key: str = "border",
    width_pt: float = 1.0,
    dashed: bool = False,
):
    conn = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    conn.line.color.rgb = rgb(color_key)
    conn.line.width = Pt(width_pt)
    conn.shadow.inherit = False
    if dashed:
        ln = conn.line._get_or_add_ln()
        prstDash = OxmlElement("a:prstDash")
        prstDash.set("val", "dash")
        ln.append(prstDash)
    return conn


def add_rect(
    slide,
    box: Tuple[float, float, float, float],
    fill_key: Optional[str] = "white",
    border_key: Optional[str] = "border",
    border_pt: float = 1.0,
    rounded: bool = False,
):
    x, y, w, h = box
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded and hasattr(shp, "adjustments") and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.04
    if fill_key is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(fill_key)
    if border_key is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = rgb(border_key)
        shp.line.width = Pt(border_pt)
    shp.shadow.inherit = False
    return shp


def add_text(
    slide,
    box: Tuple[float, float, float, float],
    text: str,
    size: float = 15.5,
    color_key: str = "body",
    bold: bool = False,
    italic: bool = False,
    font_key: str = "cn",
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    line_spacing: float = 1.22,
    margin: Tuple[float, float, float, float] = (0.02, 0.02, 0.02, 0.02),
):
    x, y, w, h = box
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin[0])
    tf.margin_right = Inches(margin[1])
    tf.margin_top = Inches(margin[2])
    tf.margin_bottom = Inches(margin[3])

    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        run.font.name = FONTS[font_key]
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = rgb(color_key)
    return tb


def add_rich_paragraphs(
    slide,
    box: Tuple[float, float, float, float],
    paragraphs: Sequence[Sequence[Tuple]],
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    line_spacing: float = 1.25,
    space_after_pt: float = 6.0,
    margin: Tuple[float, float, float, float] = (0.02, 0.02, 0.02, 0.02),
):
    """Add multi-run paragraphs. Each run tuple: (text, size, color_key, bold, font_key)."""
    x, y, w, h = box
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin[0])
    tf.margin_right = Inches(margin[1])
    tf.margin_top = Inches(margin[2])
    tf.margin_bottom = Inches(margin[3])

    for p_idx, runs in enumerate(paragraphs):
        p = tf.paragraphs[0] if p_idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after_pt)
        for item in runs:
            txt = item[0]
            sz = item[1]
            ck = item[2]
            bd = item[3] if len(item) > 3 else False
            fk = item[4] if len(item) > 4 else "cn"
            run = p.add_run()
            run.text = txt
            run.font.name = FONTS[fk]
            run.font.size = Pt(sz)
            run.font.bold = bd
            run.font.color.rgb = rgb(ck)
    return tb


def add_bullets(
    slide,
    box: Tuple[float, float, float, float],
    items: Sequence[Tuple[str, str]],
    size: float = 15.0,
    bullet_color: str = "cobalt",
    space_after_pt: float = 8.0,
):
    """Render crisp academic bullet points: [(lead_bold, detail_text), ...]."""
    paragraphs = []
    for lead, detail in items:
        runs = [("▪  ", size, bullet_color, True, "cn")]
        if lead:
            runs.append((lead, size, "ink", True, "cn"))
        if detail:
            runs.append((detail, size, "body", False, "cn"))
        paragraphs.append(runs)
    return add_rich_paragraphs(slide, box, paragraphs, line_spacing=1.25, space_after_pt=space_after_pt)


# =============================================================================
# 5. HIGH-LEVEL ACADEMIC SLIDE CHROME & COMPONENTS
# =============================================================================
def init_content_slide(
    slide,
    page: int,
    section: str,
    title: str,
    subtitle: Optional[str] = None,
    source: str = "C05 · Randomized SVD & Power Iteration",
    presenter: str = "张泽龙 / 王文杰",
):
    """Initialize a standard light academic slide (P02-P15) with header & footer."""
    set_slide_bg(slide, "bg_light")

    # Top-left breadcrumb & top-right page number
    add_text(
        slide,
        (MARGIN_X, Y_BREADCRUMB, 8.5, 0.26),
        section,
        size=FONT_SIZES["breadcrumb"],
        color_key="cobalt",
        bold=True,
        font_key="cn",
    )
    add_text(
        slide,
        (CANVAS_W - MARGIN_X - 1.6, Y_BREADCRUMB, 1.6, 0.26),
        f"{page:02d} / {TOTAL_PAGES:02d}",
        size=FONT_SIZES["breadcrumb"],
        color_key="muted",
        bold=True,
        font_key="mono",
        align=PP_ALIGN.RIGHT,
    )

    # Action Title
    add_text(
        slide,
        (MARGIN_X, Y_TITLE, CONTENT_W, 0.52),
        title,
        size=FONT_SIZES["title"],
        color_key="navy",
        bold=True,
        font_key="cn",
        line_spacing=1.12,
    )

    # Subtitle
    if subtitle:
        add_text(
            slide,
            (MARGIN_X, Y_SUBTITLE, CONTENT_W, 0.34),
            subtitle,
            size=FONT_SIZES["subtitle"],
            color_key="muted",
            bold=False,
            font_key="cn",
            line_spacing=1.15,
        )

    # Crisp header accent hairline
    add_line(slide, MARGIN_X, Y_HEADER_RULE, CANVAS_W - MARGIN_X, Y_HEADER_RULE, "border", 1.0)
    add_line(slide, MARGIN_X, Y_HEADER_RULE, MARGIN_X + 1.15, Y_HEADER_RULE, "cobalt", 2.2)

    # Footer hairline & metadata
    add_line(slide, MARGIN_X, Y_FOOTER_RULE, CANVAS_W - MARGIN_X, Y_FOOTER_RULE, "border", 0.75)
    add_text(
        slide,
        (MARGIN_X, Y_FOOTER_TEXT, 9.2, 0.28),
        source,
        size=FONT_SIZES["footer"],
        color_key="muted",
        font_key="cn",
    )
    add_text(
        slide,
        (CANVAS_W - MARGIN_X - 3.0, Y_FOOTER_TEXT, 3.0, 0.28),
        presenter,
        size=FONT_SIZES["footer"],
        color_key="muted",
        font_key="cn",
        align=PP_ALIGN.RIGHT,
    )


def add_three_line_table(
    slide,
    box: Tuple[float, float, float, float],
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths: Optional[Sequence[float]] = None,
    col_aligns: Optional[Sequence[PP_ALIGN]] = None,
    highlight_rows: Optional[Iterable[int]] = None,
    highlight_color: str = "cobalt_light",
    highlight_text_key: str = "navy",
    font_size: float = 13.5,
):
    """Academic three-line table (no vertical borders, crisp top/mid/bottom rules)."""
    x, y, w, h = box
    n_rows = len(rows) + 1
    n_cols = len(headers)
    hi_set = set(highlight_rows or [])

    tbl_shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    tbl.first_row = False
    tbl.horz_banding = False
    tbl.vert_banding = False

    if col_widths is not None:
        total = sum(col_widths)
        for j, cw in enumerate(col_widths):
            tbl.columns[j].width = Inches(w * (cw / total))

    def style_cell(cell, text: str, is_header: bool, row_idx: int, col_idx: int):
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.08)
        cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.05)
        cell.margin_bottom = Inches(0.05)

        is_hi = (not is_header) and (row_idx in hi_set)
        cell.fill.solid()
        if is_header:
            cell.fill.fore_color.rgb = rgb("surface_tint")
        elif is_hi:
            cell.fill.fore_color.rgb = rgb(highlight_color)
        else:
            cell.fill.fore_color.rgb = rgb("white")

        _set_cell_border(cell, "left", None)
        _set_cell_border(cell, "right", None)
        if is_header:
            _set_cell_border(cell, "top", HEX["border_strong"], 1.5)
            _set_cell_border(cell, "bottom", HEX["border_strong"], 1.0)
        else:
            _set_cell_border(cell, "top", None)
            if row_idx == len(rows) - 1:
                _set_cell_border(cell, "bottom", HEX["border_strong"], 1.5)
            else:
                _set_cell_border(cell, "bottom", HEX["border"], 0.6)

        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        if col_aligns is not None:
            p.alignment = col_aligns[col_idx]
        else:
            p.alignment = PP_ALIGN.LEFT if col_idx == 0 else PP_ALIGN.RIGHT
        run = p.add_run()
        run.text = str(text)
        run.font.name = FONTS["cn"]
        run.font.size = Pt(font_size)
        run.font.bold = is_header or is_hi
        if is_header:
            run.font.color.rgb = rgb("navy")
        elif is_hi:
            run.font.color.rgb = rgb(highlight_text_key)
        else:
            run.font.color.rgb = rgb("body")

    for j, hdr in enumerate(headers):
        style_cell(tbl.cell(0, j), hdr, True, -1, j)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            style_cell(tbl.cell(i + 1, j), val, False, i, j)

    return tbl_shape


def add_callout(
    slide,
    box: Tuple[float, float, float, float],
    title: str,
    body: str,
    accent_key: str = "cobalt",
    bg_key: str = "cobalt_light",
    title_size: float = 14.5,
    body_size: float = 14.0,
):
    """Restrained editorial callout box with crisp left accent bar (no heavy shadow)."""
    x, y, w, h = box
    add_rect(slide, (x, y, w, h), fill_key=bg_key, border_key=None, rounded=False)
    add_rect(slide, (x, y, 0.06, h), fill_key=accent_key, border_key=None, rounded=False)
    add_rich_paragraphs(
        slide,
        (x + 0.16, y + 0.09, w - 0.24, h - 0.14),
        [
            [(title, title_size, accent_key, True, "cn")],
            [(body, body_size, "body", False, "cn")],
        ],
        line_spacing=1.22,
        space_after_pt=4.0,
    )


def add_accent_card(
    slide,
    box: Tuple[float, float, float, float],
    accent_key: str = "cobalt",
    bg_key: str = "white",
    border_key: str = "border",
    top_bar: bool = True,
):
    """Clean academic card with optional 3pt top semantic rule."""
    x, y, w, h = box
    add_rect(slide, (x, y, w, h), fill_key=bg_key, border_key=border_key, border_pt=0.8)
    if top_bar:
        add_rect(slide, (x, y, w, 0.05), fill_key=accent_key, border_key=None)


def add_flow_node(
    slide,
    box: Tuple[float, float, float, float],
    step_tag: str,
    title: str,
    detail: str,
    accent_key: str = "cobalt",
    fill_key: str = "white",
):
    """Clean native workflow step block."""
    x, y, w, h = box
    add_accent_card(slide, box, accent_key=accent_key, bg_key=fill_key, top_bar=True)
    add_rich_paragraphs(
        slide,
        (x + 0.12, y + 0.12, w - 0.24, h - 0.18),
        [
            [(step_tag, 11.5, accent_key, True, "mono")],
            [(title, 15.5, "navy", True, "cn")],
            [(detail, 13.0, "body", False, "cn")],
        ],
        line_spacing=1.18,
        space_after_pt=4.0,
    )


def add_right_arrow(
    slide, x: float, y: float, w: float = 0.26, h: float = 0.24, color_key: str = "muted"
):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shp.fill.solid()
    shp.fill.fore_color.rgb = rgb(color_key)
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_chart_image(
    slide,
    box: Tuple[float, float, float, float],
    image_path: Path,
):
    """Embed a 300-dpi chart centered inside box while STRICTLY preserving aspect ratio."""
    p = Path(image_path)
    if not p.exists():
        raise FileNotFoundError(f"Chart asset missing: {p}")
    x, y, max_w, max_h = box
    with Image.open(p) as im:
        iw, ih = im.size
    img_aspect = iw / ih
    box_aspect = max_w / max_h
    if img_aspect >= box_aspect:
        final_w = max_w
        final_h = max_w / img_aspect
    else:
        final_h = max_h
        final_w = max_h * img_aspect
    left = x + (max_w - final_w) / 2.0
    top = y + (max_h - final_h) / 2.0
    return slide.shapes.add_picture(
        str(p), Inches(left), Inches(top), width=Inches(final_w), height=Inches(final_h)
    )
