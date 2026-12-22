"""
Part III Slides (P13-P15): Runtime Efficiency, Controlled Verification & Final Verdict.
Author: Antigravity (Member B presentation section, full-project native editable deck).
Consumes verified metrics from metrics.py and 300-dpi charts from build_charts.py.
"""

from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from ppt_theme import (
    Y_CONTENT_TOP,
    add_accent_card,
    add_bullets,
    add_callout,
    add_chart_image,
    add_line,
    add_rect,
    add_rich_paragraphs,
    add_right_arrow,
    add_text,
    add_three_line_table,
    grid_box,
    init_content_slide,
)


# =============================================================================
# P13 — RUNTIME EFFICIENCY & BLOCK-PASS COST
# =============================================================================
def build_p13(slide, ctx):
    m = ctx["metrics"]
    rt = m["primary_runtime_q2"]
    s200 = rt["200x100"]["speedup"]
    s500 = rt["500x300"]["speedup"]
    s1000 = rt["1000x800"]["speedup"]

    init_content_slide(
        slide,
        page=13,
        section="PART II · 计算效率分析",
        title=f"运行效率与计算成本：q = 2 实现 {s200:.1f}× 至 {s1000:.1f}× 稳定加速",
        subtitle="主实验全谱中位数耗时随矩阵规模扩大而拉开差距，总成本由 (2q + 2) 次矩阵块乘主导",
        source="数据来源：results/data/experiment_results.csv（每组 n = 9：3 谱 × 3 重复；Exact 为 LAPACK _gesdd 经济 SVD）",
        presenter="主讲：王文杰",
    )

    # Left 7 cols: Runtime Dumbbell Chart (6.75 x 4.55 in)
    chart_box = grid_box(1, 7, Y_CONTENT_TOP + 0.04, 4.65)
    add_chart_image(slide, chart_box, ctx["charts"]["p13_runtime_dumbbell"])

    # Bottom-left concise scope note under chart
    add_text(
        slide,
        grid_box(1, 7, 6.26, 0.52),
        f"加速比趋势：{s200:.1f}× (200×100) → {s500:.1f}× (500×300) → {s1000:.1f}× (1000×800)，矩阵越大随机低秩优势越显著。",
        size=13.0,
        color_key="navy",
        bold=True,
    )

    # Right 5 cols: Native Matrix Block-Pass Pipeline + Cost Breakdown + Scope Callout
    rx, ry, rw, rh = grid_box(8, 5, Y_CONTENT_TOP + 0.04, 5.20)
    add_accent_card(slide, (rx, ry, rw, 2.34), accent_key="navy", bg_key="white")
    add_text(slide, (rx + 0.20, ry + 0.14, rw - 0.40, 0.34), "矩阵访问管线：N_block = 2q + 2 次块乘", size=15.5, color_key="navy", bold=True)

    # 3 mini blocks in a horizontal pipeline
    py = ry + 0.56
    ph = 0.80
    bw1, bw2, bw3 = 1.18, 1.72, 1.18
    bx1 = rx + 0.18
    bx2 = bx1 + bw1 + 0.32
    bx3 = bx2 + bw2 + 0.32

    add_rect(slide, (bx1, py, bw1, ph), fill_key="cobalt_light", border_key="cobalt", border_pt=1.0)
    add_rich_paragraphs(
        slide,
        (bx1 + 0.04, py + 0.08, bw1 - 0.08, ph - 0.14),
        [
            [("A Ω", 14.0, "navy", True, "math")],
            [("1 次块乘", 11.5, "cobalt", True, "cn")],
        ],
        align=PP_ALIGN.CENTER,
        line_spacing=1.20,
    )
    add_right_arrow(slide, bx1 + bw1 + 0.06, py + 0.30, 0.20, 0.20, color_key="cobalt")

    add_rect(slide, (bx2, py, bw2, ph), fill_key="teal_light", border_key="teal", border_pt=1.2)
    add_rich_paragraphs(
        slide,
        (bx2 + 0.04, py + 0.08, bw2 - 0.08, ph - 0.14),
        [
            [("[AᵀQ → AZ]^q", 13.5, "navy", True, "math")],
            [("2q 次块乘", 11.5, "teal_dark", True, "cn")],
        ],
        align=PP_ALIGN.CENTER,
        line_spacing=1.20,
    )
    add_right_arrow(slide, bx2 + bw2 + 0.06, py + 0.30, 0.20, 0.20, color_key="teal")

    add_rect(slide, (bx3, py, bw3, ph), fill_key="cobalt_light", border_key="cobalt", border_pt=1.0)
    add_rich_paragraphs(
        slide,
        (bx3 + 0.04, py + 0.08, bw3 - 0.08, ph - 0.14),
        [
            [("Qᵀ A", 14.0, "navy", True, "math")],
            [("1 次块乘", 11.5, "cobalt", True, "cn")],
        ],
        align=PP_ALIGN.CENTER,
        line_spacing=1.20,
    )

    # Quantitative summary for q=2, ell=15
    add_rich_paragraphs(
        slide,
        (rx + 0.20, ry + 1.48, rw - 0.40, 0.78),
        [
            [("在推荐配置 q = 2, ℓ = 15 下：", 13.2, "ink", True, "cn")],
            [("共 6 次矩阵块乘（等效 (2q+2)ℓ = 90 次 MatVec），以高效 BLAS-3 GEMM 批量执行。", 12.6, "body", False, "cn")],
        ],
        line_spacing=1.22,
        space_after_pt=2.5,
    )

    # Exact runtime comparison mini-table
    add_three_line_table(
        slide,
        (rx, ry + 2.48, rw, 1.46),
        headers=["规模", "Exact (ms)", "RSVD q=2", "加速比"],
        rows=[
            ["200×100", f"{rt['200x100']['exact_median_ms']:.2f}", f"{rt['200x100']['rsvd_median_ms']:.2f} ms", f"{s200:.1f}×"],
            ["500×300", f"{rt['500x300']['exact_median_ms']:.2f}", f"{rt['500x300']['rsvd_median_ms']:.2f} ms", f"{s500:.1f}×"],
            ["1000×800", f"{rt['1000x800']['exact_median_ms']:.2f}", f"{rt['1000x800']['rsvd_median_ms']:.2f} ms", f"{s1000:.1f}×"],
        ],
        col_widths=[1.25, 1.20, 1.35, 1.00],
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        highlight_rows=[2],
        highlight_color="cobalt_light",
        highlight_text_key="cobalt",
        font_size=12.8,
    )

    # Scope clarification callout
    add_callout(
        slide,
        (rx, ry + 4.08, rw, 1.10),
        "公平对比边界声明",
        "此处基线为稠密经济 SVD（_gesdd 全分解截断），非稀疏/迭代部分 SVD（如 svds）；大矩阵随机方法在稠密场景具备显著工程优势。",
        accent_key="muted",
        bg_key="surface_tint",
        title_size=12.8,
        body_size=11.8,
    )


# =============================================================================
# P14 — INDEPENDENT REPRODUCTION & CONTROLLED TIMING VERIFICATION
# =============================================================================
def build_p14(slide, ctx):
    m = ctx["metrics"]
    ctrl = m["controlled_1000x800"]
    q2_ctrl = ctrl["by_q"][2]
    p13_speedup = m["primary_runtime_q2"]["1000x800"]["speedup"]

    init_content_slide(
        slide,
        page=14,
        section="PART II · 独立复现与受控验证",
        title="独立复现与受控基准：结果完全可复现，加速规律稳健成立",
        subtitle="成员 B 独立拉取仓库隔离重跑全量实验，并补充单线程 OpenBLAS 预热受控计时与 68 项自动化测试",
        source="数据来源：docs/checkpoint/reproduction_report.md · results/controlled/timing_summary.csv · tests/",
        presenter="主讲：王文杰",
    )

    # Left 5 cols: 3 Crisp Verification Cards
    cards = [
        (
            "162 / 162",
            "全量记录独立复现完整匹配",
            "隔离目录重跑完整实验流水线，162 条配置键与原仓库 CSV 逐条对应，未篡改原始数据与图表。",
            "cobalt",
        ),
        (
            "≤ 6.67×10⁻¹⁶",
            "误差指标在机器浮点精度内一致",
            "最优误差最大差 0.0，相对误差最大差 2.22×10⁻¹⁶，误差比最大差 6.66×10⁻¹⁶（耗时受硬件线程影响另行受控测量）。",
            "teal",
        ),
        (
            "68 / 68",
            "pytest 自动化回归测试全部通过",
            "覆盖矩阵生成、精确 SVD、交替 QR 幂迭代、随机 SVD、162 键笛卡尔积及 82.40°/51.55° 子空间回归。",
            "navy",
        ),
    ]

    for idx, (metric_str, card_title, card_desc, accent) in enumerate(cards):
        cy = Y_CONTENT_TOP + 0.04 + idx * 1.78
        box = grid_box(1, 5, cy, 1.62)
        cx, cy0, cw, ch = box
        add_accent_card(slide, box, accent_key=accent, bg_key="white")
        add_text(
            slide,
            (cx + 0.20, cy0 + 0.14, cw - 0.40, 0.44),
            metric_str,
            size=24.0,
            color_key=accent,
            bold=True,
            font_key="en",
        )
        add_text(
            slide,
            (cx + 0.20, cy0 + 0.58, cw - 0.40, 0.32),
            card_title,
            size=14.0,
            color_key="navy",
            bold=True,
        )
        add_text(
            slide,
            (cx + 0.20, cy0 + 0.90, cw - 0.40, 0.66),
            card_desc,
            size=12.4,
            color_key="body",
            line_spacing=1.20,
        )

    # Right 7 cols: Controlled 1-thread Timing Chart (6.95 x 4.55 in) + Distinction Callout
    chart_box = grid_box(6, 7, Y_CONTENT_TOP + 0.02, 4.28)
    add_chart_image(slide, chart_box, ctx["charts"]["p14_controlled_timing"])

    add_callout(
        slide,
        grid_box(6, 7, 5.92, 0.86),
        f"受控基准验证：q = 2 耗时 {q2_ctrl['median_ms']:.2f} ms（相对 Exact {ctrl['exact_median_ms']:.2f} ms 加速 {q2_ctrl['speedup']:.1f}×）",
        f"口径区分：P13 的 {p13_speedup:.1f}× 为主实验三谱默认线程中位数；本页 {q2_ctrl['speedup']:.1f}× 为单线程 OpenBLAS（2 预热 + 10 随机轮次，Fast 谱），验证线性迭代成本稳健。",
        accent_key="cobalt",
        bg_key="cobalt_light",
        title_size=12.8,
        body_size=11.4,
    )


# =============================================================================
# P15 — FINAL VERDICT, LIMITATIONS & TEAM DIVISION
# =============================================================================
def build_p15(slide, ctx):
    m = ctx["metrics"]
    ang_slow = m["angle_summary_q2"]["slow"]
    ctrl_q2_spd = m["controlled_1000x800"]["by_q"][2]["speedup"]
    p13_spd = m["primary_runtime_q2"]["1000x800"]["speedup"]

    init_content_slide(
        slide,
        page=15,
        section="PART II · 核心结论与展望",
        title="回答开篇问题：15 个随机方向能否逼近前 10 个主奇异方向？",
        subtitle="取决于目标：低秩矩阵重构（是，q = 2 全达标）vs. 主奇异子空间精确恢复（慢衰减谱下未必）",
        source="项目完整交付：代码 · 162 条原始与复现记录 · 135 条子空间分析 · 68 项测试 · 论文与汇报",
        presenter="共同答辩：章泽龙 / 王文杰",
    )

    # Top 6:6 Dual Verdict Cards
    left_v = grid_box(1, 6, Y_CONTENT_TOP + 0.04, 2.52)
    lx, ly, lw, lh = left_v
    add_rect(slide, left_v, fill_key="cobalt_light", border_key="cobalt", border_pt=1.2)
    add_rect(slide, (lx, ly, lw, 0.08), fill_key="cobalt", border_key=None)
    add_text(slide, (lx + 0.24, ly + 0.18, lw - 0.48, 0.34), "维度一 · 全局矩阵重构（Frobenius 误差）", size=13.5, color_key="cobalt", bold=True)
    add_text(slide, (lx + 0.24, ly + 0.54, lw - 0.48, 0.52), "能 — q = 2 实现 27 / 27 全达标", size=21.5, color_key="navy", bold=True)
    add_bullets(
        slide,
        (lx + 0.24, ly + 1.14, lw - 0.48, 1.28),
        [
            ("精度稳定：", "全部 9 个基准矩阵 × 3 种子均满足 R_F ≤ 1.01（最大超额仅 0.64%）。"),
            ("效率显著：", f"1000×800 规模下相对稠密 SVD 加速 {p13_spd:.1f}×（单线程受控验证 {ctrl_q2_spd:.1f}×）。"),
        ],
        size=13.5,
        bullet_color="cobalt",
        space_after_pt=6.0,
    )

    right_v = grid_box(7, 6, Y_CONTENT_TOP + 0.04, 2.52)
    rx, ry, rw, rh = right_v
    add_rect(slide, right_v, fill_key="vermilion_light", border_key="vermilion", border_pt=1.2)
    add_rect(slide, (rx, ry, rw, 0.08), fill_key="vermilion", border_key=None)
    add_text(slide, (rx + 0.24, ry + 0.18, rw - 0.48, 0.34), "维度二 · 主奇异子空间恢复（最大主夹角）", size=13.5, color_key="vermilion", bold=True)
    add_text(slide, (rx + 0.24, ry + 0.54, rw - 0.48, 0.52), f"未必 — 慢衰减谱极端偏转 {ang_slow['max']:.2f}°", size=21.5, color_key="vermilion", bold=True)
    add_bullets(
        slide,
        (rx + 0.24, ry + 1.14, rw - 0.48, 1.28),
        [
            ("谱依赖悬殊：", "Fast（均值 0.31°）与 Clear Gap（0.011°）精准对齐，但 Slow 均值达 33.64°。"),
            ("工程警示：", "若下游依赖主方向（如载荷/特征子空间），需更高 q、更大 p 或随机块 Krylov。"),
        ],
        size=13.5,
        bullet_color="vermilion",
        space_after_pt=6.0,
    )

    # Middle 3 Columns: Limitations & Future Work (y=4.22, h=1.52)
    lims = [
        ("局限 1 · 基线范围", "仅对比稠密全量 _gesdd；后续应纳入 scipy.sparse.linalg.svds 与稀疏/核外大规模真实矩阵。", "navy"),
        ("局限 2 · 参数探索", "固定 k=10, p=5；慢衰减谱下可测试更大过采样 p 或 Randomized Block Krylov 提升子空间收敛。", "teal"),
        ("局限 3 · 实证数据", "当前基于三类合成谱矩阵；下一步可在文本 TF-IDF、图像与推荐评分等真实高维数据上验证。", "cobalt"),
    ]
    for i, (lt, ld, ac) in enumerate(lims):
        box = grid_box(1 + i * 4, 4, 4.24, 1.50)
        bx, by, bw, bh = box
        add_accent_card(slide, box, accent_key=ac, bg_key="white")
        add_text(slide, (bx + 0.18, by + 0.14, bw - 0.36, 0.32), lt, size=14.0, color_key=ac, bold=True)
        add_text(slide, (bx + 0.18, by + 0.50, bw - 0.36, 0.92), ld, size=12.6, color_key="body", line_spacing=1.24)

    # Bottom Closing Thesis & Team Contribution Banner (y=5.90, h=0.88)
    banner = grid_box(1, 12, 5.90, 0.88)
    bx, by, bw, bh = banner
    add_rect(slide, banner, fill_key="navy", border_key=None)
    add_rect(slide, (bx, by, 0.10, bh), fill_key="vermilion", border_key=None)
    add_rich_paragraphs(
        slide,
        (bx + 0.24, by + 0.11, bw - 0.40, 0.68),
        [
            [
                ("一句话核心带走：", 14.5, "cobalt_mid", True, "cn"),
                ("Frobenius 误差达标只保证重构值接近最优，不保证主奇异子空间已被准确恢复。", 14.5, "white", True, "cn"),
            ],
            [
                ("团队分工：", 11.4, "border", True, "cn"),
                ("章泽龙（算法、初版实验与理论章节） · 王文杰（独立复现、子空间分析、受控基准、68 项测试与实验章节） | 感谢聆听，欢迎提问！", 11.4, "border", False, "cn"),
            ],
        ],
        line_spacing=1.24,
        space_after_pt=4.0,
    )
