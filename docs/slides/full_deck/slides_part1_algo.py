"""
Part I Slides (P01-P05): Algorithm, Mathematical Foundations & Randomized SVD.
Author: Antigravity (Member A presentation section, full-project native editable deck).
Uses shared theme & grid contracts from ppt_theme.py.
"""

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from ppt_theme import (
    CANVAS_H,
    CANVAS_W,
    CONTENT_W,
    FONTS,
    MARGIN_X,
    Y_CONTENT_TOP,
    add_accent_card,
    add_bullets,
    add_callout,
    add_flow_node,
    add_line,
    add_rect,
    add_rich_paragraphs,
    add_right_arrow,
    add_text,
    add_three_line_table,
    grid_box,
    init_content_slide,
    rgb,
    set_slide_bg,
)


def _add_matrix_block(
    slide,
    box,
    label: str,
    dim_text: str,
    fill_key: str,
    border_key: str,
    text_key: str = "navy",
    sub_key: str = "muted",
    label_size: float = 16.0,
    dim_size: float = 11.5,
):
    """Draw a clean geometric matrix block with centered symbol and dimension below."""
    x, y, w, h = box
    add_rect(slide, (x, y, w, h), fill_key=fill_key, border_key=border_key, border_pt=1.3)
    add_text(
        slide,
        (x + 0.02, y + 0.02, w - 0.04, h - 0.04),
        label,
        size=label_size,
        color_key=text_key,
        bold=True,
        font_key="math",
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    if dim_text:
        add_text(
            slide,
            (x - 0.12, y + h + 0.05, w + 0.24, 0.28),
            dim_text,
            size=dim_size,
            color_key=sub_key,
            bold=False,
            font_key="mono",
            align=PP_ALIGN.CENTER,
        )


def _add_badge(slide, box, text: str, fill_key: str, text_key: str = "white", size: float = 11.0):
    x, y, w, h = box
    shp = add_rect(slide, (x, y, w, h), fill_key=fill_key, border_key=None, rounded=True)
    if hasattr(shp, "adjustments") and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.25
    add_text(
        slide,
        (x + 0.04, y + 0.01, w - 0.08, h - 0.02),
        text,
        size=size,
        color_key=text_key,
        bold=True,
        font_key="cn",
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )


# =============================================================================
# P01 — COVER SLIDE (Deep Academic Navy + Native Geometric Compression Visual)
# =============================================================================
def build_p01(slide, ctx):
    set_slide_bg(slide, "navy_dark")

    # Left crisp vertical accent rule & top subtle geometric bar
    add_rect(slide, (0.0, 0.0, 0.14, CANVAS_H), fill_key="cobalt", border_key=None)
    add_line(slide, 0.72, 1.08, 12.60, 1.08, "navy", 1.2)
    add_line(slide, 0.72, 1.08, 2.65, 1.08, "cobalt_mid", 2.4)

    # Course & Project Eyebrow
    add_text(
        slide,
        (0.72, 0.56, 8.8, 0.36),
        "高维数据分析 · 课程期末项目汇报   |   PROJECT C05",
        size=13.0,
        color_key="cobalt_mid",
        bold=True,
        font_key="cn",
    )
    add_text(
        slide,
        (9.8, 0.56, 2.8, 0.36),
        "01 / 15",
        size=12.0,
        color_key="muted",
        bold=True,
        font_key="mono",
        align=PP_ALIGN.RIGHT,
    )

    # Main Title (Left 7.2 in)
    add_rich_paragraphs(
        slide,
        (0.72, 1.48, 7.15, 2.25),
        [
            [("15 个随机方向，能否逼近", 36.0, "white", True, "cn")],
            [("前 10 个主奇异方向？", 36.0, "cobalt_mid", True, "cn")],
        ],
        line_spacing=1.22,
        space_after_pt=6.0,
    )

    # English Subtitle & Research Subtitle
    add_text(
        slide,
        (0.72, 3.65, 7.10, 0.85),
        "随机奇异值分解（Randomized SVD）与幂迭代在三类谱结构下的\n重构精度、主子空间保真度与计算效率系统评测",
        size=16.5,
        color_key="border",
        bold=False,
        font_key="cn",
        line_spacing=1.35,
    )

    # 3 Compact Key Numbers Strip on Cover
    cover_stats = [
        ("162 条", "受控实验（9 矩阵 / 54 配置）", "cobalt_mid"),
        ("27 / 27", "q = 2 全谱 Frobenius 达标", "teal"),
        ("82.40°", "慢衰减下主子空间极端偏转", "vermilion_soft"),
    ]
    for i, (num, desc, ck) in enumerate(cover_stats):
        bx = 0.72 + i * 2.42
        add_rect(slide, (bx, 4.78, 2.24, 1.05), fill_key="navy", border_key=None, rounded=False)
        add_rect(slide, (bx, 4.78, 2.24, 0.045), fill_key=ck, border_key=None)
        add_text(
            slide,
            (bx + 0.12, 4.88, 2.00, 0.48),
            num,
            size=23.0,
            color_key=ck,
            bold=True,
            font_key="en",
        )
        add_text(
            slide,
            (bx + 0.10, 5.40, 2.06, 0.36),
            desc,
            size=10.0,
            color_key="border",
            font_key="cn",
            line_spacing=1.15,
        )

    # Right Native Vector Visual: A_{m×n} -> Ω_{n×15} -> Q_{m×15} -> Â_{10}
    panel_x, panel_y, panel_w, panel_h = 8.15, 1.50, 4.48, 4.35
    add_rect(slide, (panel_x, panel_y, panel_w, panel_h), fill_key="navy", border_key="cobalt", border_pt=1.0)
    add_text(
        slide,
        (panel_x + 0.20, panel_y + 0.16, panel_w - 0.40, 0.34),
        "核心降维几何：从高维矩阵到低维草图",
        size=13.0,
        color_key="cobalt_mid",
        bold=True,
    )

    # Visual row 1: A (m×n) * Omega (n×15) -> Y (m×15)
    add_rect(slide, (panel_x + 0.25, panel_y + 0.75, 1.42, 1.55), fill_key="navy_dark", border_key="cobalt_mid", border_pt=1.4)
    add_text(slide, (panel_x + 0.25, panel_y + 1.25, 1.42, 0.50), "A", size=24, color_key="white", bold=True, font_key="math", align=PP_ALIGN.CENTER)
    add_text(slide, (panel_x + 0.20, panel_y + 2.34, 1.52, 0.28), "1000 × 800", size=11, color_key="border", font_key="mono", align=PP_ALIGN.CENTER)

    add_text(slide, (panel_x + 1.72, panel_y + 1.28, 0.28, 0.40), "×", size=18, color_key="cobalt_mid", bold=True, font_key="en", align=PP_ALIGN.CENTER)

    add_rect(slide, (panel_x + 2.04, panel_y + 0.92, 0.42, 1.22), fill_key="cobalt", border_key="cobalt_mid", border_pt=1.2)
    add_text(slide, (panel_x + 2.04, panel_y + 1.32, 0.42, 0.36), "Ω", size=16, color_key="white", bold=True, font_key="math", align=PP_ALIGN.CENTER)
    add_text(slide, (panel_x + 1.84, panel_y + 2.34, 0.84, 0.28), "800×15", size=10.5, color_key="cobalt_mid", font_key="mono", align=PP_ALIGN.CENTER)

    add_right_arrow(slide, panel_x + 2.58, panel_y + 1.40, 0.30, 0.22, color_key="cobalt_mid")

    add_rect(slide, (panel_x + 3.00, panel_y + 0.75, 0.46, 1.55), fill_key="teal", border_key="white", border_pt=1.1)
    add_text(slide, (panel_x + 3.00, panel_y + 1.30, 0.46, 0.40), "Q", size=18, color_key="white", bold=True, font_key="math", align=PP_ALIGN.CENTER)
    add_text(slide, (panel_x + 2.80, panel_y + 2.34, 0.90, 0.28), "1000×15", size=10.5, color_key="teal_light", font_key="mono", align=PP_ALIGN.CENTER)

    add_text(slide, (panel_x + 3.55, panel_y + 1.26, 0.80, 0.52), "仅 15 列\n正交基", size=11.0, color_key="border", align=PP_ALIGN.LEFT)

    # Bottom panel note inside diagram
    add_line(slide, panel_x + 0.22, panel_y + 2.82, panel_x + panel_w - 0.22, panel_y + 2.82, "cobalt", 0.9, dashed=True)
    add_rich_paragraphs(
        slide,
        (panel_x + 0.22, panel_y + 2.98, panel_w - 0.44, 1.25),
        [
            [("核心追问：", 13.0, "vermilion_soft", True, "cn"), ("低维投影能否同时保证", 13.0, "white", False, "cn")],
            [("① 全局矩阵重构误差接近理论最优？", 12.5, "cobalt_mid", False, "cn")],
            [("② 估计主子空间真实对齐真实前 10 维？", 12.5, "vermilion_soft", False, "cn")],
        ],
        line_spacing=1.28,
        space_after_pt=4.0,
    )

    # Footer metadata on cover
    add_line(slide, 0.72, 6.26, 12.60, 6.26, "navy", 1.2)
    add_rich_paragraphs(
        slide,
        (0.72, 6.42, 8.2, 0.72),
        [
            [("小组成员：", 14.0, "cobalt_mid", True, "cn"),
             ("章泽龙（Part I · 算法原理与实现）   ·   王文杰（Part II · 实验验证与发现）", 14.0, "white", False, "cn")],
            [("代码仓库：github.com/Evander03/C05-Randomized-SVD   |   Python / NumPy / SciPy", 11.5, "muted", False, "mono")],
        ],
        line_spacing=1.30,
        space_after_pt=3.0,
    )
    add_text(
        slide,
        (9.5, 6.46, 3.1, 0.50),
        "2026 年春季 / 高维数据分析",
        size=13.0,
        color_key="border",
        align=PP_ALIGN.RIGHT,
    )


# =============================================================================
# P02 — RESEARCH MOTIVATION, 3 QUESTIONS & PRESENTER ROADMAP
# =============================================================================
def build_p02(slide, ctx):
    init_content_slide(
        slide,
        page=2,
        section="PART I · 研究背景与问题定义",
        title="研究动机：大规模高维矩阵截断 SVD 的瓶颈与三大研究问题",
        subtitle="以极低维度随机草图替代全量分解，系统评估精度、子空间保真度与效率边界",
        source="背景参考：Halko, Martinsson & Tropp (SIAM Review, 2011) · C05 项目框架",
        presenter="主讲：章泽龙",
    )

    # Left 5 cols: Motivation & Pain Point
    left_box = grid_box(1, 5, Y_CONTENT_TOP + 0.04, 5.18)
    add_accent_card(slide, left_box, accent_key="navy", bg_key="white")
    lx, ly, lw, lh = left_box
    add_text(slide, (lx + 0.22, ly + 0.18, lw - 0.44, 0.38), "为什么需要随机 SVD？", size=18.0, color_key="navy", bold=True)
    add_bullets(
        slide,
        (lx + 0.22, ly + 0.62, lw - 0.44, 2.66),
        [
            ("高维数据普遍具备低秩近似需求：", "降维、推荐系统、图像压缩与特征提取通常只需前 k 个主奇异方向（如 k = 10）。"),
            ("传统稠密 SVD 代价过高：", "经济 SVD 复杂度达 O(mn·min(m, n))，必须先算出全部奇异值再截断丢弃。"),
            ("核心现实矛盾：", "奇异值衰减缓慢时，单次随机投影易受尾部噪声污染，精度与速度如何权衡？"),
        ],
        size=13.6,
        bullet_color="cobalt",
        space_after_pt=7.0,
    )

    # Bottom mini box inside left card: Presenter split roadmap
    add_rect(slide, (lx + 0.20, ly + 3.44, lw - 0.40, 1.54), fill_key="bg_light", border_key="border", border_pt=0.8)
    add_text(slide, (lx + 0.32, ly + 3.54, lw - 0.64, 0.28), "汇报路线与分工", size=13.5, color_key="navy", bold=True)
    add_rich_paragraphs(
        slide,
        (lx + 0.32, ly + 3.86, lw - 0.64, 1.06),
        [
            [("Part I (P01–P05) · 章泽龙：", 12.5, "cobalt", True, "cn"),
             ("理论基础、随机 SVD 流程与幂迭代原理", 12.5, "body", False, "cn")],
            [("Part II (P06–P15) · 王文杰：", 12.5, "vermilion", True, "cn"),
             ("162 条实验复现、谱分化、子空间反例与效率验证", 12.5, "body", False, "cn")],
        ],
        line_spacing=1.24,
        space_after_pt=5.0,
    )

    # Right 7 cols: Three Progressive Research Questions
    rq_data = [
        (
            "RQ 1",
            "全局重构精度：能否用 ℓ = 15 逼近前 k = 10 理论最优？",
            "在 Fast / Slow / Clear Gap 三类谱结构与 3 种矩阵规模下，多少次幂迭代 q 才能将相对 Frobenius 误差稳定压到理论最优的 1% 超额以内（R_F ≤ 1.01）？",
            "cobalt",
            "cobalt_light",
        ),
        (
            "RQ 2",
            "主子空间恢复：Frobenius 达标意味着方向也准确吗？",
            "当 R_F ≤ 1.01 时，估计左主子空间 span(Ûₖ) 与真实 span(Uₖ) 的最大主夹角 θ_max 是否同样很小？慢衰减谱是否存在“误差达标但方向大幅偏转”的陷阱？",
            "vermilion",
            "vermilion_light",
        ),
        (
            "RQ 3",
            "计算效率边界：幂迭代加速收益与理论开销是否匹配？",
            "相比 NumPy 稠密经济 SVD（LAPACK _gesdd），随机 SVD 在推荐迭代次数下能获得多少倍加速？在单线程受控环境下是否保持线性迭代开销？",
            "teal",
            "teal_light",
        ),
    ]

    for idx, (tag, q_title, q_desc, accent, bg) in enumerate(rq_data):
        ry = Y_CONTENT_TOP + 0.04 + idx * 1.78
        box = grid_box(6, 7, ry, 1.60)
        bx, by, bw, bh = box
        add_rect(slide, box, fill_key="white", border_key="border", border_pt=0.9)
        add_rect(slide, (bx, by, 0.08, bh), fill_key=accent, border_key=None)
        _add_badge(slide, (bx + 0.24, by + 0.18, 0.78, 0.34), tag, fill_key=accent, text_key="white", size=11.5)
        add_text(
            slide,
            (bx + 1.14, by + 0.17, bw - 1.30, 0.38),
            q_title,
            size=15.0,
            color_key="navy",
            bold=True,
        )
        add_text(
            slide,
            (bx + 0.24, by + 0.64, bw - 0.42, 0.86),
            q_desc,
            size=13.5,
            color_key="body",
            line_spacing=1.26,
        )


# =============================================================================
# P03 — SVD & ECKART-YOUNG-MIRSKY OPTIMALITY
# =============================================================================
def build_p03(slide, ctx):
    init_content_slide(
        slide,
        page=3,
        section="PART I · 理论基础",
        title="SVD 与 Eckart–Young–Mirsky 定理：低秩逼近的理论下界",
        subtitle="截断前 k 个奇异三元组给出任意秩-k 近似的 Frobenius 最优解，也是本实验的精确基准",
        source="实现基准：src/exact_svd.py 调用 np.linalg.svd(A, full_matrices=False)（LAPACK _gesdd）",
        presenter="主讲：章泽龙",
    )

    # Top-left (7 cols): Native SVD Decomposition Dimension Diagram
    diag_box = grid_box(1, 7, Y_CONTENT_TOP + 0.04, 3.00)
    dx, dy, dw, dh = diag_box
    add_accent_card(slide, diag_box, accent_key="navy", bg_key="white")
    add_text(
        slide,
        (dx + 0.22, dy + 0.16, dw - 0.44, 0.36),
        "秩-k 截断 SVD 几何结构：A ≈ Aₖ = Uₖ Σₖ Vₖᵀ",
        size=16.0,
        color_key="navy",
        bold=True,
    )

    # Matrix A
    _add_matrix_block(slide, (dx + 0.28, dy + 0.78, 1.32, 1.50), "A", "m × n", "surface_tint", "navy", "navy", "muted", 22, 11.5)
    add_text(slide, (dx + 1.66, dy + 1.30, 0.36, 0.42), "≈", size=22, color_key="cobalt", bold=True, font_key="math", align=PP_ALIGN.CENTER)

    # Matrix U_k
    _add_matrix_block(slide, (dx + 2.08, dy + 0.78, 0.62, 1.50), "Uₖ", "m × k", "cobalt_light", "cobalt", "cobalt", "cobalt", 15, 11.0)
    # Matrix Sigma_k
    _add_matrix_block(slide, (dx + 2.86, dy + 1.18, 0.68, 0.68), "Σₖ", "k × k", "teal_light", "teal", "teal_dark", "teal_dark", 15, 11.0)
    # Matrix V_k^T
    _add_matrix_block(slide, (dx + 3.70, dy + 1.18, 1.32, 0.68), "Vₖᵀ", "k × n", "cobalt_light", "cobalt", "cobalt", "cobalt", 15, 11.0)

    # Discarded tail representation
    add_text(slide, (dx + 5.10, dy + 1.30, 0.26, 0.40), "+", size=18, color_key="muted", bold=True, align=PP_ALIGN.CENTER)
    _add_matrix_block(slide, (dx + 5.42, dy + 0.96, 1.34, 1.12), "尾部残差", "j = k+1 .. r", "vermilion_light", "vermilion", "vermilion", "vermilion", 13.5, 10.5)

    # Top-right (5 cols): Eckart-Young-Mirsky Formula Card
    eym_box = grid_box(8, 5, Y_CONTENT_TOP + 0.04, 3.00)
    ex, ey, ew, eh = eym_box
    add_accent_card(slide, eym_box, accent_key="cobalt", bg_key="white")
    add_text(slide, (ex + 0.22, ey + 0.16, ew - 0.44, 0.36), "Eckart–Young–Mirsky 最优性定理", size=16.0, color_key="navy", bold=True)
    add_rect(slide, (ex + 0.22, ey + 0.64, ew - 0.44, 1.05), fill_key="cobalt_light", border_key="cobalt", border_pt=0.8)
    add_rich_paragraphs(
        slide,
        (ex + 0.28, ey + 0.72, ew - 0.56, 0.92),
        [
            [("min (rank(B) ≤ k)  ‖A − B‖_F  =  ‖A − Aₖ‖_F", 15.0, "navy", True, "math")],
            [("=  √( σₖ₊₁² + σₖ₊₂² + ⋯ + σᵣ² )", 15.5, "cobalt", True, "math")],
        ],
        align=PP_ALIGN.CENTER,
        line_spacing=1.32,
        space_after_pt=4.0,
    )
    add_text(
        slide,
        (ex + 0.22, ey + 1.82, ew - 0.44, 1.08),
        "由此定义不可逾越的理论最优相对误差：\nE_opt = ‖A − Aₖ‖_F / ‖A‖_F\n任何秩-k 近似算法都满足 E_rel ≥ E_opt（即误差比 R_F ≥ 1）。",
        size=13.5,
        color_key="body",
        line_spacing=1.28,
    )

    # Bottom full-width (12 cols): Baseline comparison table (Exact vs RSVD)
    tbl_box = grid_box(1, 12, 4.74, 2.02)
    add_three_line_table(
        slide,
        tbl_box,
        headers=["方法角色", "核心实现与计算路径", "理论时间复杂度", "本实验中的定位"],
        rows=[
            [
                "稠密精确 SVD (Exact)",
                "np.linalg.svd(A, full_matrices=False)（LAPACK _gesdd 全量经济分解后截断）",
                "O(m n · min(m, n))",
                "提供真实 A_k、E_opt 与 U_k 基准（非迭代部分 SVD）",
            ],
            [
                "随机 SVD (RSVD)",
                "随机高斯投影构造 ℓ = k + p 维低维正交基 Q，仅对小矩阵 B (ℓ × n) 做 SVD",
                "O((2q + 2) m n ℓ + (m + n) ℓ²)",
                "当 ℓ ≪ min(m, n) 时，把高维分解转化为少量矩阵乘法",
            ],
        ],
        col_widths=[2.1, 4.5, 2.4, 3.2],
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT],
        highlight_rows=[1],
        highlight_color="cobalt_light",
        highlight_text_key="navy",
        font_size=13.0,
    )


# =============================================================================
# P04 — RANDOMIZED SVD 4-STEP PIPELINE & OVERSAMPLING
# =============================================================================
def build_p04(slide, ctx):
    init_content_slide(
        slide,
        page=4,
        section="PART I · 算法原理",
        title="随机 SVD 四步架构：将 1000×800 压缩至 15×800 的确定性分解",
        subtitle="两阶段解耦：阶段 A 借助过采样随机草图捕获列空间，阶段 B 在低维子空间内执行精确 SVD",
        source="核心代码：src/randomized_svd.py（k = 10, p = 5, ℓ = k + p = 15）",
        presenter="主讲：章泽龙",
    )

    # Stage headers
    add_rect(slide, grid_box(1, 6, Y_CONTENT_TOP + 0.02, 0.34), fill_key="cobalt_light", border_key=None)
    add_text(slide, grid_box(1, 6, Y_CONTENT_TOP + 0.04, 0.30), "阶段 A：随机范围查找（Randomized Range Finder）", size=12.5, color_key="cobalt", bold=True, align=PP_ALIGN.CENTER)

    add_rect(slide, grid_box(7, 6, Y_CONTENT_TOP + 0.02, 0.34), fill_key="teal_light", border_key=None)
    add_text(slide, grid_box(7, 6, Y_CONTENT_TOP + 0.04, 0.30), "阶段 B：低维确定性投影分解（Direct SVD on B）", size=12.5, color_key="teal_dark", bold=True, align=PP_ALIGN.CENTER)

    # 4 horizontal flow nodes across 12 cols
    node_y = Y_CONTENT_TOP + 0.46
    node_h = 2.02
    node_w = 2.74
    gap = 0.42
    steps = [
        ("STEP 01", "高斯随机投影", "生成随机矩阵 Ω (n × ℓ)\n元素 Ωᵢⱼ ~ N(0, 1)\n计算草图 Y = AΩ\n规模：m × 15", "cobalt"),
        ("STEP 02", "正交化提取基", "对 Y 做薄 QR 分解\nQ = orth(Y)\n得到正交基 Q (m × 15)\n近似满足 A ≈ QQᵀA", "cobalt"),
        ("STEP 03", "低维压缩投影", "构造小矩阵 B = QᵀA\n维度从 1000×800\n骤降至 15 × 800\n压缩比达 66.7×", "teal"),
        ("STEP 04", "小矩阵精确 SVD", "B = Ũ Σ Vᵀ\n回映射 Û = Q Ũ\n截取前 k = 10 列\n输出 Âₖ = Ûₖ Σₖ Vₖᵀ", "teal"),
    ]
    for i, (tag, title, detail, accent) in enumerate(steps):
        nx = MARGIN_X + i * (node_w + gap)
        add_flow_node(slide, (nx, node_y, node_w, node_h), tag, title, detail, accent_key=accent, fill_key="white")
        if i < 3:
            add_right_arrow(slide, nx + node_w + 0.08, node_y + node_h / 2.0 - 0.12, 0.26, 0.24, color_key=accent)

    # Bottom-left (7 cols): Dimension Collapse Visual (1000×800 -> 15×800)
    vis_box = grid_box(1, 7, 4.18, 2.58)
    vx, vy, vw, vh = vis_box
    add_accent_card(slide, vis_box, accent_key="navy", bg_key="white")
    add_text(slide, (vx + 0.22, vy + 0.14, vw - 0.44, 0.34), "维度坍缩直觉：为什么阶段 B 几乎零耗时？", size=15.5, color_key="navy", bold=True)

    # Big A rectangle vs thin B strip
    _add_matrix_block(slide, (vx + 0.35, vy + 0.56, 1.85, 1.38), "原矩阵 A", "1000 × 800\n（800,000 元素）", "surface_tint", "navy", "navy", "muted", 15.0, 10.2)
    add_right_arrow(slide, vx + 2.38, vy + 1.12, 0.38, 0.26, color_key="cobalt")
    add_text(slide, (vx + 2.28, vy + 0.76, 0.62, 0.30), "QᵀA", size=12.0, color_key="cobalt", bold=True, font_key="math", align=PP_ALIGN.CENTER)

    _add_matrix_block(slide, (vx + 2.94, vy + 1.06, 1.92, 0.38), "B = QᵀA", "15 × 800（仅 12,000 元素）\n元素数量缩小 66.7×", "teal_light", "teal", "teal_dark", "teal_dark", 13.0, 10.2)

    add_text(
        slide,
        (vx + 5.10, vy + 0.62, 1.80, 1.72),
        "对 B 做经济 SVD\n复杂度仅为\nO(n·ℓ²)\n\n远小于\nO(m·n²)",
        size=13.0,
        color_key="body",
        line_spacing=1.24,
    )

    # Bottom-right (5 cols): Oversampling p=5 Callout + Guarantee
    ov_box = grid_box(8, 5, 4.18, 2.58)
    ox, oy, ow, oh = ov_box
    add_accent_card(slide, ov_box, accent_key="cobalt", bg_key="white")
    add_text(slide, (ox + 0.22, oy + 0.14, ow - 0.44, 0.34), "为什么要过采样 p = 5（ℓ = 15 > k = 10）？", size=15.5, color_key="navy", bold=True)
    add_bullets(
        slide,
        (ox + 0.22, oy + 0.56, ow - 0.44, 1.88),
        [
            ("对抗随机抽样方差：", "仅抽 k = 10 个随机方向难以高概率张成完整前 10 维列空间。"),
            ("缓冲尾部谱泄漏：", "额外 5 维吸收第 11 维以后的截断泄漏，将尾部误差放大系数压低至常数级。"),
            ("极低边际代价：", "多算 5 列几乎不增加成本，却显著提升基础投影稳定性。"),
        ],
        size=13.5,
        bullet_color="cobalt",
        space_after_pt=6.0,
    )


# =============================================================================
# P05 — POWER ITERATION & QR STABILIZATION + HANDOFF TO PART II
# =============================================================================
def build_p05(slide, ctx):
    init_content_slide(
        slide,
        page=5,
        section="PART I · 核心加速与稳定化机制",
        title="幂迭代与交替 QR 稳定化：如何衰减尾部奇异值干扰？",
        subtitle="将截断边界比值 ρ = σₖ₊₁ / σₖ 衰减为 ρ²q⁺¹，并用每步正交化防止浮点下溢失正交",
        source="核心代码：src/power_iteration.py · 下一部分由王文杰汇报系统实验验证",
        presenter="主讲：章泽龙",
    )

    # Left 6 cols: Spectral Weight Attenuation Principle + Table of ρ^(2q+1)
    left_box = grid_box(1, 6, Y_CONTENT_TOP + 0.04, 4.28)
    lx, ly, lw, lh = left_box
    add_accent_card(slide, left_box, accent_key="cobalt", bg_key="white")
    add_text(slide, (lx + 0.22, ly + 0.16, lw - 0.44, 0.36), "幂迭代机理：指数级衰减尾部权重", size=16.5, color_key="navy", bold=True)

    add_rect(slide, (lx + 0.22, ly + 0.58, lw - 0.44, 0.94), fill_key="cobalt_light", border_key="cobalt", border_pt=0.8)
    add_rich_paragraphs(
        slide,
        (lx + 0.26, ly + 0.66, lw - 0.52, 0.80),
        [
            [("Y = (AAᵀ)^q A Ω  =  U Σ^(2q+1) Vᵀ Ω", 15.5, "navy", True, "math")],
            [("边界比值 ρ = σₖ₊₁ / σₖ ≤ 1  ⟶  衰减为  ρ^(2q+1)", 13.0, "cobalt", True, "cn")],
        ],
        align=PP_ALIGN.CENTER,
        line_spacing=1.28,
        space_after_pt=4.0,
    )

    # Concrete attenuation numbers across 3 spectra
    add_three_line_table(
        slide,
        (lx + 0.22, ly + 1.66, lw - 0.44, 2.00),
        headers=["谱类型", "单步比值 ρ", "q = 0 (ρ¹)", "q = 2 (ρ⁵)", "q = 5 (ρ¹¹)"],
        rows=[
            ["Clear Gap", "0.1000", "0.1000", "1.0×10⁻⁵", "1.0×10⁻¹¹"],
            ["Fast 指数", "0.8187", "0.8187", "0.3679", "0.1108"],
            ["Slow 幂律", "0.9535", "0.9535", "0.7880", "0.5920"],
        ],
        col_widths=[1.35, 1.05, 1.05, 1.10, 1.15],
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        highlight_rows=[2],
        highlight_color="vermilion_light",
        highlight_text_key="vermilion",
        font_size=12.5,
    )
    add_text(
        slide,
        (lx + 0.22, ly + 3.80, lw - 0.44, 0.36),
        "直觉预判：Slow 谱在 q = 2 时尾部权重仍达 0.788，边界高度拥挤！",
        size=12.4,
        color_key="vermilion",
        bold=True,
    )

    # Right 6 cols: Stabilized Subspace Iteration Pseudocode
    right_box = grid_box(7, 6, Y_CONTENT_TOP + 0.04, 4.28)
    rx, ry, rw, rh = right_box
    add_accent_card(slide, right_box, accent_key="navy", bg_key="white")
    add_text(slide, (rx + 0.22, ry + 0.16, rw - 0.44, 0.34), "数值稳定化：交替 QR 归一化（Subspace Iteration）", size=15.0, color_key="navy", bold=True)

    # Code block
    add_rect(slide, (rx + 0.22, ry + 0.58, rw - 0.44, 2.34), fill_key="navy_dark", border_key=None)
    code_lines = [
        ("Algorithm 1: Stabilized Randomized Power Iteration", "cobalt_mid", True),
        ("1:  Y ← A Ω                    # 初始随机投影 (m × ℓ)", "white", False),
        ("2:  Q ← orth(Y)                # 薄 QR 正交化", "white", False),
        ("3:  for i = 1, ..., q do", "cobalt_mid", True),
        ("4:      Z ← orth(Aᵀ Q)         # 防止 (AAᵀ)^q 奇异值下溢", "teal_light", False),
        ("5:      Q ← orth(A Z)          # 保持列间数值正交性", "teal_light", False),
        ("6:  end for", "cobalt_mid", True),
        ("7:  return Q                   # 供阶段 B 构造 B = QᵀA", "white", False),
    ]
    add_rich_paragraphs(
        slide,
        (rx + 0.34, ry + 0.66, rw - 0.68, 2.18),
        [[(line, 11.4, ck, bd, "mono")] for line, ck, bd in code_lines],
        line_spacing=1.18,
        space_after_pt=1.5,
    )

    # Why not naive (AA^T)^q
    add_callout(
        slide,
        (rx + 0.22, ry + 3.04, rw - 0.44, 1.08),
        "为什么绝不直接计算 (AAᵀ)^q AΩ？",
        "直接累乘会使小奇异值按 σ^(2q+1) 迅速淹没在双精度机器精度 (≈2.2×10⁻¹⁶) 下导致列向量坍缩；每半步调用 orth()（薄 QR）可保证条件数恒为 1。",
        accent_key="vermilion",
        bg_key="vermilion_light",
        title_size=13.0,
        body_size=12.0,
    )

    # Bottom Handoff Banner to Part II (Member B)
    handoff_box = grid_box(1, 12, 6.00, 0.78)
    hx, hy, hw, hh = handoff_box
    add_rect(slide, handoff_box, fill_key="navy", border_key=None)
    add_rect(slide, (hx, hy, 0.10, hh), fill_key="cobalt_mid", border_key=None)
    add_rich_paragraphs(
        slide,
        (hx + 0.26, hy + 0.14, hw - 0.50, 0.54),
        [
            [
                ("Part I → Part II 衔接：", 14.5, "cobalt_mid", True, "cn"),
                ("理论预言了三类谱的分化——接下来由王文杰通过 162 条实验、主子空间夹角与受控计时逐一验证。", 14.5, "white", False, "cn"),
            ]
        ],
        valign=MSO_ANCHOR.MIDDLE,
    )
