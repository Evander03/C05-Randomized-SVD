"""
Master PPTX Assembler for C05-Randomized-SVD Full Project Presentation (15 Slides).
Combines:
- Shared Visual Theme & Grid (ppt_theme.py)
- Frozen Chart Contract (chart_specs.py)
- Verified Metrics & 7 Custom 300-DPI Charts + P06-P12 (Codex gpt-6.3-astra)
- P01-P05 & P13-P15 + Full Speaker Notes & Assembly (Antigravity)

Output: docs/slides/C05_Randomized_SVD_Presentation.pptx
"""

import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

DECK_DIR = Path(__file__).resolve().parent
REPO_ROOT = DECK_DIR.parents[2]
OUTPUT_PPTX = REPO_ROOT / "docs" / "slides" / "C05_Randomized_SVD_Presentation.pptx"

if str(DECK_DIR) not in sys.path:
    sys.path.insert(0, str(DECK_DIR))

from chart_specs import CHART_SPECS, MANIFEST_PATH
from metrics import load_all_metrics
from ppt_theme import CANVAS_H, CANVAS_W, TOTAL_PAGES
from slides_part1_algo import build_p01, build_p02, build_p03, build_p04, build_p05
from slides_part2_exp import (
    build_p06,
    build_p07,
    build_p08,
    build_p09,
    build_p10,
    build_p11,
    build_p12,
)
from slides_part3_eff import build_p13, build_p14, build_p15


def load_charts_map() -> dict:
    """Resolve all 7 required chart PNGs from manifest.json / CHART_SPECS."""
    charts = {}
    if MANIFEST_PATH.exists():
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        for cid, spec in CHART_SPECS.items():
            entry = manifest.get(cid)
            p = Path(entry["path"]) if isinstance(entry, dict) and "path" in entry else spec.path
            if not p.is_absolute():
                p = (DECK_DIR / p).resolve()
            if not p.exists():
                p = spec.path
            if not p.exists():
                raise FileNotFoundError(f"Missing chart asset for {cid}: {p}")
            charts[cid] = p
    else:
        for cid, spec in CHART_SPECS.items():
            if not spec.path.exists():
                raise FileNotFoundError(f"Missing chart asset for {cid}: {spec.path}")
            charts[cid] = spec.path
    return charts


def build_speaker_notes(m: dict) -> dict:
    """Return structured Chinese speaker notes for all 15 slides."""
    ang_slow = m["angle_summary_q2"]["slow"]
    climax = m["climax"]
    rt = m["primary_runtime_q2"]
    ctrl = m["controlled_1000x800"]
    return {
        1: (
            "【P01 封面 · 章泽龙开场，约 30 秒】\n"
            "各位老师、同学大家好！我们小组（章泽龙、王文杰）汇报的课题是 C05 随机奇异值分解与幂迭代。\n"
            "今天的汇报围绕一个非常具体的问题展开：只用 15 个随机方向，到底能不能逼近一个高维矩阵的前 10 个主奇异方向？\n"
            "本次汇报分两部分：前 5 页由我介绍算法原理与数值稳定机制；第 6 到 15 页由王文杰展示 162 条系统实验、主子空间偏转反例以及受控效率验证。"
        ),
        2: (
            "【P02 研究动机与三大问题 · 章泽龙，约 45 秒】\n"
            "在高维数据分析中，我们通常只需要前 k 个主奇异成分（本实验取 k=10），但传统稠密 SVD 必须先算出全部奇异值再截断，复杂度高达 O(mn·min(m,n))。\n"
            "随机 SVD 通过低维随机草图绕开全量分解，但我们想系统回答三个递进的问题：1) 多少次幂迭代 q 能把 Frobenius 重构误差压到理论最优的 1% 超额内；"
            "2) 误差达标是否意味着主子空间方向也准确恢复；3) 在真实计算中能获得多少倍加速。"
        ),
        3: (
            "【P03 理论基础：SVD 与 Eckart-Young-Mirsky · 章泽龙，约 45 秒】\n"
            "根据 Eckart-Young-Mirsky 定理，截断前 k 个奇异三元组 A_k 给出了任意秩-k 矩阵逼近的 Frobenius 理论最优解 E_opt。\n"
            "注意我们这里的 Exact SVD 基准调用的是 NumPy 的 np.linalg.svd(A, full_matrices=False)，即 LAPACK _gesdd 稠密经济 SVD 后截断，它提供精确的理论下界 A_k 与 U_k。"
        ),
        4: (
            "【P04 随机 SVD 四步流程 · 章泽龙，约 60 秒】\n"
            "随机 SVD 采用经典的两阶段架构：阶段 A 先用高斯随机矩阵 Ω (n×15) 计算草图 Y=AΩ，再通过薄 QR 提取 15 列正交基 Q；"
            "阶段 B 把原矩阵投影到 Q 上构造小矩阵 B=Q^T A——对 1000×800 的矩阵，维度瞬间从 80 万元素坍缩到 15×800（缩小 66.7 倍），再对 B 做确定性小矩阵 SVD 即可。\n"
            "我们额外设置了过采样 p=5（ℓ=15），以极小的计算增量缓冲随机抽样方差和尾部谱泄漏。"
        ),
        5: (
            "【P05 幂迭代与交替 QR 稳定化 · 章泽龙，约 60 秒】\n"
            "当奇异值衰减缓慢时，单次投影会混入大量尾部噪声。幂迭代相当于把奇异值谱提升到 2q+1 次方，从而将截断边界比值 ρ = σ_11/σ_10 衰减为 ρ^(2q+1)。\n"
            "注意看左侧表格：在 q=2 时，Clear Gap 的边界权重已衰减到 10^-5，但 Slow 谱仍高达 0.788。\n"
            "工程上我们绝不直接算 (AA^T)^q AΩ，因为小奇异值会在双精度下迅速下溢失正交；而是每半步执行一次 orth() 薄 QR。接下来请王文杰展示完整的实验验证结果！"
        ),
        6: (
            "【P06 实验设计与 162 条记录 · 王文杰接棒，约 45 秒】\n"
            "谢谢章泽龙！接下来由我汇报实验设计与核心发现。我们设计了受控因子实验：3 种矩阵规模 × 3 类奇异值谱，构成 9 个固定基准矩阵。\n"
            "在每个基准矩阵上，我们对比 1 个 Exact SVD 和 5 档幂迭代 q ∈ {0,1,2,3,5} 的 RSVD，固定 k=10, p=5, ℓ=15，并做 3 次随机种子重复（42, 43, 44），共产生 27 条 Exact 与 135 条 RSVD，合计 162 条成对评测记录。"
        ),
        7: (
            "【P07 三类奇异值谱 · 王文杰，约 45 秒】\n"
            "这三类谱代表了三种截然不同的低秩逼近难度：Fast 按指数衰减，截断边界比值 σ_11/σ_10 为 0.8187；"
            "Clear Gap 在第 10 与第 11 个奇异值之间存在 10 倍断崖，比值仅 0.1000；而最棘手的是 Slow 幂律衰减，边界比值高达 0.9535，意味着第 10 维与第 11 维几乎难以区分。"
        ),
        8: (
            "【P08 理论可压缩性与误差比 R_F · 王文杰，约 45 秒】\n"
            "因为三类矩阵本身的可压缩性完全不同——看右侧三线表，Fast 前 10 维就占据 98.17% 的能量，而 Slow 在 1000×800 下前 10 维只占 40.33%，理论最优相对误差 E_opt 本身就高达 0.7725。\n"
            "所以绝不能用绝对误差 ≤ 1% 来评价算法，而必须用误差比 R_F = E_rel / E_opt。我们的 1% 目标指的是超额误差不超过理论最优的 1%（R_F ≤ 1.01）。同时请记住一个悬念：R_F 达标就一定足够了吗？"
        ),
        9: (
            "【P09 总体重构精度 · 王文杰，约 50 秒】\n"
            "先看总体重构精度。在 q=0 无幂迭代时，三类谱全部不达标（0/27）；加到 q=1 时，Fast 和 Clear Gap 全部过线，但 Slow 仍有 6/9 不达标（总计 21/27）；"
            "当 q=2 时，全部 9 个矩阵 × 3 次重复实现 27/27 全场景达标，所有曲线紧贴虚线理论下界，且 q=3、q=5 边际收益迅速饱和。"
        ),
        10: (
            "【P10 谱分化与 q=2 推荐 · 王文杰，约 50 秒】\n"
            "为了看清极小误差的分化，我们把最坏超额误差 100(R_F-1)% 画在对数坐标上。Clear Gap 借助 0.1^5 = 10^-5 的衰减在 q=2 几乎贴近机器精度（空心下三角为绘图截断显示下限）；"
            "Fast 降至 0.0070%；而 Slow 在 q=2 仍有 0.636% 的最坏超额，但已稳定跨过 1% 阈值线。因此从矩阵重构角度，q=2 是性价比最高的默认推荐配置。"
        ),
        11: (
            "【P11 主子空间恢复检验 · 王文杰，约 55 秒】\n"
            "现在揭晓前面的悬念！我们进一步计算了估计左主子空间与真实主子空间的最大主夹角 θ_max^(U)（0° 表示完全重合，90° 表示存在正交方向）。\n"
            f"在 q=2 全员 Frobenius 达标的情况下，Fast 均值仅 0.31°、Clear Gap 仅 0.011°，但 Slow 谱的均值高达 {ang_slow['mean']:.2f}°、中位数 {ang_slow['median']:.2f}°，最大值竟然达到 {ang_slow['max']:.2f}°！即使迭代到 q=5，Slow 最大夹角仍有 23.92°。"
        ),
        12: (
            "【P12 全场高潮：+0.64% vs 82.40° 机理 · 王文杰，约 70 秒】\n"
            f"这是本项目最核心的发现：在 Slow、200×100、q=2、seed=42 这条运行中，全局 Frobenius 超额误差只有 +{climax['excess_fro_pct']:.2f}%（完全达标），"
            f"但最大左主夹角高达 {climax['left_max_angle_deg']:.2f}°（右主夹角 {climax['right_max_angle_deg']:.2f}°），且其余 9 个夹角都在 0.04°–16.34° 之间，说明偏转高度集中在第 10 维截断边界！\n"
            "左下点图说明这不是共享种子 42 的孤例——排除 seed=42 后，独立种子仍出现 51.55° 偏转。右下的解析验证更直接揭示了本质：在 200×100 Slow 矩阵上，哪怕人为把第 10 和第 11 奇异方向彻底互换（夹角 90°），Frobenius 超额误差也仅仅增加 +0.201%！因此：矩阵重构达标绝不等价于主子空间准确恢复。"
        ),
        13: (
            "【P13 运行效率与块乘成本 · 王文杰，约 50 秒】\n"
            f"再看计算效率。在主实验全谱中位数口径下，q=2 在三种规模分别实现了 {rt['200x100']['speedup']:.1f}×、{rt['500x300']['speedup']:.1f}× 和 {rt['1000x800']['speedup']:.1f}× 加速（1000×800 从 883.13 ms 降至 36.96 ms）。\n"
            "从右侧管线可以看到，算法一共执行 2q+2 次矩阵块乘，在 q=2, ℓ=15 时仅需 6 次 BLAS-3 块乘（等效 90 次 MatVec）。同时我们明确声明：这里的 Exact 基线是稠密全量 _gesdd 分解，而非稀疏迭代部分 SVD。"
        ),
        14: (
            "【P14 独立复现与受控验证 · 王文杰，约 50 秒】\n"
            "作为成员 B，我还完成了全流程独立复现与工程审计：隔离目录重跑完整流水线，162 条记录与原仓库逐条对应，所有误差指标最大差不超过 6.67×10^-16，并补充了 68 项 pytest 回归测试全部通过。\n"
            f"考虑到主实验受默认多线程和冷启动波动影响，我们专门在单线程 OpenBLAS 下做了 2 次预热 + 10 轮随机化受控基准（1000×800 Fast）：q=2 中位耗时 {ctrl['by_q'][2]['median_ms']:.2f} ms，相对 Exact {ctrl['exact_median_ms']:.2f} ms 稳定加速 {ctrl['by_q'][2]['speedup']:.1f}×，耗时随 q 呈严格线性增长。"
        ),
        15: (
            "【P15 总结与展望 · 王文杰收尾，约 45 秒】\n"
            "最后回到开篇的问题：15 个随机方向能否逼近前 10 个主奇异方向？答案一分为二：\n"
            f"如果目标是全局矩阵重构，答案是“能”——q=2 实现 27/27 全达标，并带来 {rt['1000x800']['speedup']:.1f}×（受控 {ctrl['by_q'][2]['speedup']:.1f}×）加速；"
            f"如果目标是精确恢复可解释的主奇异子空间，慢衰减谱下答案是“未必”——必须警惕 +0.64% 误差下 {ang_slow['max']:.2f}° 的方向偏转。\n"
            "我们也总结了三点后续改进方向，以上就是我们小组的全部汇报，感谢各位老师和同学，欢迎提问！"
        ),
    }


def assemble() -> Path:
    metrics = load_all_metrics(REPO_ROOT)
    charts = load_charts_map()
    ctx = {
        "metrics": metrics,
        "charts": charts,
        "repo_root": REPO_ROOT,
    }

    prs = Presentation()
    prs.slide_width = Inches(CANVAS_W)
    prs.slide_height = Inches(CANVAS_H)
    blank_layout = prs.slide_layouts[6]

    builders = [
        build_p01,
        build_p02,
        build_p03,
        build_p04,
        build_p05,
        build_p06,
        build_p07,
        build_p08,
        build_p09,
        build_p10,
        build_p11,
        build_p12,
        build_p13,
        build_p14,
        build_p15,
    ]
    assert len(builders) == TOTAL_PAGES, f"Expected {TOTAL_PAGES} builders, got {len(builders)}"

    notes_map = build_speaker_notes(metrics)

    for page_idx, builder in enumerate(builders, start=1):
        slide = prs.slides.add_slide(blank_layout)
        builder(slide, ctx)
        notes_slide = slide.notes_slide
        notes_slide.notes_text_frame.text = notes_map[page_idx]

    OUTPUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT_PPTX))
    print(f"[OK] Saved {TOTAL_PAGES}-slide native editable PPTX -> {OUTPUT_PPTX}")
    return OUTPUT_PPTX


if __name__ == "__main__":
    assemble()
