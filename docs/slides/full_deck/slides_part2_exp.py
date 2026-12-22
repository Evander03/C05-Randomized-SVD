"""Editable experiment slides P06–P12. All geometry is in the frozen theme's inches."""
from math import cos, radians, sin
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

if __package__:
    from . import ppt_theme as t
    from .chart_specs import CHART_SPECS
    from .metrics import SHAPES, SPECTRA, load_all_metrics
else:
    import ppt_theme as t
    from chart_specs import CHART_SPECS
    from metrics import SHAPES, SPECTRA, load_all_metrics

NAMES = {'fast': 'Fast', 'slow': 'Slow', 'gap': 'Clear Gap'}
ACCENTS = {'fast': 'cobalt', 'slow': 'vermilion', 'gap': 'teal'}
CENTER, LEFT = PP_ALIGN.CENTER, PP_ALIGN.LEFT


def _metrics(ctx):
    """Accept the shared context, a namespace, or the metrics mapping itself."""
    if isinstance(ctx, dict):
        if 'total_records' in ctx:
            return ctx
        data = ctx.get('metrics')
    else:
        data = getattr(ctx, 'metrics', None)
    return data if data is not None else load_all_metrics()


def _text(slide, box, text, size=14, color='body', bold=False, align=LEFT, font='cn'):
    return t.add_text(slide, box, text, size=size, color_key=color, bold=bold, align=align,
                      font_key=font, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.0, margin=(0,0,0,0))


def _chart(slide, box, name):
    return t.add_chart_image(slide, box, CHART_SPECS[name].path)


def _row(slide, count, y, height, render):
    """Space cards evenly with a dedicated clear gutter for each arrow."""
    gap = .36
    width = (t.CONTENT_W - (count-1)*gap) / count
    for i in range(count):
        x = t.MARGIN_X + i*(width+gap)
        render(i, (x, y, width, height))
        if i < count-1:
            t.add_right_arrow(slide, x+width+.06, y+height/2-.1, .24, .20, 'muted')


def _spec_table(slide, box, headers, rows, widths):
    t.add_three_line_table(slide, box, headers, rows, col_widths=widths,
                           highlight_rows=[1], highlight_color='vermilion_light',
                           highlight_text_key='vermilion', font_size=13)


def build_p06(slide, ctx):
    m = _metrics(ctx)
    # 54 is the per-spectrum count, not the per-matrix multiplier.
    t.init_content_slide(slide, page=6, section='Part II · 实验设计与评测体系',
        title='受控因子实验设计：9 个基准矩阵 × 18 条记录 = 162 条记录',
        subtitle='每类谱对应 3 种矩阵规模，共 54 条记录。固定基准矩阵，只改变算法、迭代次数和投影种子。',
        source='来源：src/matrix_generator.py、results/data/experiment_results.csv', presenter='主讲：王文杰')
    steps = [('矩阵构造', '3 种规模 × 3 类谱，固定矩阵种子'),
             ('随机投影与幂迭代', '投影到 15 维，比较 5 个 q 取值'),
             ('精度与耗时评测', '以 Exact SVD 为基准，逐组比较')]
    def node(i, box):
        t.add_flow_node(slide, box, f'{i+1:02d}', *steps[i], accent_key=('navy','cobalt','teal')[i])
    _row(slide, 3, 1.56, 1.25, node)
    t.add_three_line_table(slide, t.grid_box(1,7,3.02,3.68), ['维度','取值范围','说明'], [
        ['矩阵规模', '200×100, 500×300, 1000×800', '均为高矩阵'],
        ['奇异值谱', 'Fast / Slow / Clear Gap', '控制衰减速度'],
        ['核心参数', 'k=10, p=5, ℓ=15, q∈{0,1,2,3,5}', '只改变 q'],
        ['重复与随机种子', '3 次重复, seed ∈ {42, 43, 44}', '固定输入矩阵']],
        col_widths=[1.65,3.72,1.69], col_aligns=[LEFT]*3, font_size=13)
    x,y,w,_ = t.grid_box(8,5,3.02,3.68)
    t.add_accent_card(slide, (x,y,w,2.23))
    _text(slide,(x+.1,3.20,w-.2,.38),'9 个基准矩阵 × (1 Exact + 5 RSVD) × 3 次重复',13,'navy',True,CENTER)
    _text(slide,(x+.1,3.66,w-.2,.79),str(m['total_records']),44,'cobalt',True,CENTER,'en')
    _text(slide,(x+.1,4.55,w-.2,.39),f"{m['exact_records']} 条 Exact + {m['rsvd_records']} 条 RSVD",16,'navy',True,CENTER)
    t.add_callout(slide,(x,5.41,w,1.29),'固定矩阵，配对比较',
                  '同一矩阵上的各组共用输入。重复投影或计时不会增加独立矩阵的数量。',body_size=13)


def build_p07(slide, ctx):
    m = _metrics(ctx)
    t.init_content_slide(slide, page=7, section='Part II · 实验设计',
        title='三类典型奇异值谱：截断边界决定低秩逼近难度',
        subtitle='固定目标秩 k = 10。第 11 个奇异值越接近第 10 个，幂迭代就越难区分这两个方向。',
        source='来源：src/matrix_generator.py，按解析公式绘制前 30 个奇异值', presenter='主讲：王文杰')
    _chart(slide,t.grid_box(1,12,1.54,3.35),'p07_spectra_triptych')
    formulas = ('σⱼ = exp[−0.2(j − 1)]', 'σⱼ = 1 / √j', '1 → 0.1（断崖 10×）')
    intuition = ('尾部按固定比例衰减，较易逼近。','边界两侧大小接近，方向易混淆。','边界处骤降，前十个方向易分离。')
    for i,s in enumerate(SPECTRA):
        box = t.grid_box(1+4*i,4,5.04,1.72)
        x,y,w,_ = box
        color = ACCENTS[s]
        t.add_accent_card(slide,box,accent_key=color)
        _text(slide,(x+.15,y+.14,w-.30,.35),NAMES[s]+'   '+formulas[i],14.5,color,True)
        _text(slide,(x+.15,y+.57,w-.3,.48),f"σ₁₁ / σ₁₀ = {m['boundary_ratios'][s]:.4f}",20,'navy',True,font='math')
        _text(slide,(x+.15,y+1.17,w-.3,.34),intuition[i],13.5)


def build_p08(slide, ctx):
    m = _metrics(ctx)
    t.init_content_slide(slide, page=8, section='Part II · 评价指标',
        title='理论最优误差与可压缩性：为何必须用误差比 R_F 评测？',
        subtitle='谱和规模决定了秩 10 近似的误差下限。用同一矩阵的最优误差作分母，才能比较算法损失。',
        source='来源：results/data/experiment_results.csv，按 Exact SVD 的最优相对误差计算能量保留率',
        presenter='主讲：王文杰')
    box = t.grid_box(1,5,1.58,4.35)
    x,_,w,_ = box
    t.add_accent_card(slide,box,accent_key='navy')
    metrics = [('实际重构误差','E_rel = ‖A − Âₖ‖_F / ‖A‖_F'),
               ('秩 k 理论最优误差','E_opt = ‖A − Aₖ‖_F / ‖A‖_F'),
               ('相对最优误差比','R_F = E_rel / E_opt ≥ 1')]
    for i,(label,formula) in enumerate(metrics):
        y = 1.75 + i*.94
        _text(slide,(x+.21,y,w-.42,.30),label,13.5,'muted',True)
        _text(slide,(x+.21,y+.32,w-.42,.43),formula,18,'cobalt' if i==2 else 'navy',font='math')
        if i<2:
            t.add_line(slide,x+.21,y+.84,x+w-.21,y+.84)
    t.add_callout(slide,(x+.13,4.60,w-.26,1.17),'1% 达标线：R_F ≤ 1.01',
                  '超出理论最优误差的比例不超过 1%，并非要求绝对误差 ≤ 1%。',body_size=13)
    box = t.grid_box(6,7,1.58,4.35)
    x,y,w,_ = box
    t.add_accent_card(slide,box,accent_key='navy')
    _text(slide,(x+.17,1.78,w-.34,.40),'前 10 项能量保留率   η₁₀ = 1 − E_opt²',17,'navy',True)
    _text(slide,(x+.17,2.22,w-.34,.32),'前三列为各规模的能量保留率，末列为 1000×800 的最优误差。',13,'muted')
    rows = [[NAMES[s], *[f"{m['energy_retention'][s,shape]:.2f}%" for shape in SHAPES],
             f"{m['optimal_error'][s,SHAPES[-1]]:.4f}"] for s in SPECTRA]
    _spec_table(slide,(x+.15,2.74,w-.3,2.20),['谱类型','200×100','500×300','1000×800','E_opt'],rows,[1.4,1.31,1.31,1.48,1.15])
    _text(slide,(x+.17,5.09,w-.34,.60),'Slow 在最大矩阵上仅保留 40.33% 的能量，最优相对误差仍达 0.7725。',13.5,'vermilion',True)
    strip = t.grid_box(1,12,6.08,.68)
    t.add_rect(slide,strip,'cobalt_light',None)
    _text(slide,strip,'仅有全局 Frobenius 误差 R_F 足够吗？第 11–12 页将用主子空间夹角检验结构保真度。',15,'navy',True,CENTER)


def build_p09(slide, ctx):
    m = _metrics(ctx)
    t.init_content_slide(slide, page=9, section='Part II · 实验结果',
        title='总体重构精度：q = 2 实现全场景 27 / 27 达标 (R_F ≤ 1.01)',
        subtitle='曲线表示每种规模 3 次重复的平均相对误差。达标数按单次运行统计，每个 q 共 27 次。',
        source='来源：results/data/experiment_results.csv，虚线为同一矩阵的理论最优误差', presenter='主讲：王文杰')
    _chart(slide,t.grid_box(1,12,1.54,3.75),'p09_relative_error_triptych')
    counts = m['pass_counts_by_q']
    notes = ('达标',f"Slow 仅 {m['pass_counts_by_spec_q']['slow',1]}/9",'全达标 ✓','收益递减')
    def step(i,box):
        q = (0,1,2,3)[i]
        x,y,w,_ = box
        color = ('muted','navy','cobalt','teal_dark')[i]
        t.add_accent_card(slide,box,accent_key=color,bg_key='cobalt_light' if i==2 else 'white')
        _text(slide,(x+.06,y+.13,w-.12,.38),'q = 3, 5' if i==3 else f'q = {q}',15,color,True,CENTER)
        _text(slide,(x+.03,y+.57,w-.06,.52),f'{counts[q]}/27   {notes[i]}',15,color,True,CENTER)
    _row(slide,4,5.42,1.34,step)


def build_p10(slide, ctx):
    m = _metrics(ctx)
    t.init_content_slide(slide, page=10, section='Part II · 谱分化与选型',
        title='谱分化机理：最坏超额误差与 q = 2 推荐配置',
        subtitle='每类谱取 9 次运行中的最大超额误差。Slow 收敛最慢，决定了本实验首次全部达标所需的 q。',
        source='来源：results/data/experiment_results.csv，每组 3 种规模 × 3 次重复', presenter='主讲：王文杰')
    _chart(slide,t.grid_box(1,7,1.56,4.75),'p10_excess_error_log')
    x,y,w,_ = t.grid_box(8,5,1.56,5.18)
    _text(slide,(x,y,w,.37),'最坏超额误差   max 100(R_F − 1)%',15.5,'navy',True)
    def pct(v):
        if v < 1e-5:
            return '<10⁻⁵%'
        return f'{v:.{2 if v>=10 else 3 if v>=.1 else 4}f}%'
    rows = [[s.title(), *[pct(m['worst_excess_pct'][s,q]) for q in (0,1,2)]] for s in SPECTRA]
    _spec_table(slide,(x,2.04,w,1.94),['谱类型','q = 0','q = 1','q = 2'],rows,[.98,1.24,1.29,1.36])
    t.add_accent_card(slide,(x,4.14,w,1.23),top_bar=False)
    _text(slide,(x+.14,4.23,w-.28,.39),'边界衰减因子  ρ_q = (σ₁₁ / σ₁₀)²ᑫ⁺¹',15,'navy',True)
    b = m['boundary_ratios']
    _text(slide,(x+.14,4.68,w-.28,.56),f"q = 2 时，Gap 为 (0.1)⁵ = 10⁻⁵，\nFast 为 {b['fast']**5:.2f}，Slow 仍为 {b['slow']**5:.2f}。",13.5)
    t.add_callout(slide,(x,5.53,w,1.21),'实践推荐：默认取 q = 2',
                  '以重构精度为目标，27 次运行的超额误差均在 1% 以内。继续迭代的收益递减。',body_size=13)


def build_p11(slide, ctx):
    m = _metrics(ctx)
    t.init_content_slide(slide, page=11, section='Part II · 深化发现',
        title='深化检验：主子空间恢复与 Frobenius 精度出现显著背离',
        subtitle='q = 2 时，三类谱的重构误差都达标，但 Slow 的最大左主夹角均值仍为 33.64°。',
        source='来源：results/extended/subspace_angles.csv，折线为均值，Slow 竖线表示最小值至最大值',
        presenter='主讲：王文杰')
    _chart(slide,t.grid_box(1,7,1.56,4.65),'p11_subspace_angles')
    x,y,w,_ = t.grid_box(8,5,1.56,5.16)
    t.add_accent_card(slide,(x,y,w,1.54),accent_key='navy')
    _text(slide,(x+.14,1.69,w-.28,.33),'最大左主夹角',15,'navy',True)
    _text(slide,(x+.14,2.08,w-.28,.41),'θ_max⁽ᵁ⁾ = arccos(σ_min(Uₖᵀ Ûₖ)) ∈ [0°, 90°]',14.5,'ink',font='math')
    _text(slide,(x+.14,2.58,w-.28,.33),'0° 表示完全重合，90° 表示存在正交方向。',13)
    _text(slide,(x,3.26,w,.33),'q = 2 时的最大左主夹角（每类 n = 9）',14.5,'navy',True)
    a = m['angle_summary_q2']
    rows = [[s.title(),*[f"{a[s][k]:.{3 if s=='gap' else 2}f}°" for k in ('mean','median','max')]] for s in SPECTRA]
    _spec_table(slide,(x,3.72,w,1.78),['谱类型','均值','中位数','最大值'],rows,[1,1.2,1.2,1.2])
    peak = m['angle_summary_by_spec_q']['slow',5]['max']
    t.add_callout(slide,(x,5.66,w,1.06),f'Slow 在 q = 5 时的最大夹角仍达 {peak:.2f}°',
                  '在小角区，Gap 每轮迭代后夹角约为原来的 10⁻²。',accent_key='vermilion',
                  bg_key='vermilion_light', title_size=13.5,body_size=13)


def _principal_diagram(slide, box, angle):
    """Editable principal-vector section. All arrows and the arc share one origin."""
    x,y,w,_ = box
    t.add_accent_card(slide,box,top_bar=False)
    ox,oy = x+.91,y+2.03
    plane = slide.shapes.add_shape(MSO_SHAPE.PARALLELOGRAM, Inches(x+.19), Inches(oy-.22),
                                   Inches(3.05), Inches(.44))
    plane.fill.solid()
    plane.fill.fore_color.rgb = t.rgb('cobalt_light')
    plane.line.color.rgb = t.rgb('cobalt_mid')
    plane.line.width = Pt(.85)
    plane.shadow.inherit = False
    t.add_line(slide,ox,oy,ox,oy-1.71,'border',1.15,dashed=True)
    extent = 1.68
    # Rotate about the arrow's centre, translating it so its tail stays at the origin.
    cx = ox + extent*cos(radians(angle))/2
    cy = oy - extent*sin(radians(angle))/2
    estimated = t.add_right_arrow(slide,cx-extent/2,cy-.09,extent,.18,'vermilion')
    estimated.rotation = -angle
    t.add_right_arrow(slide,ox,oy-.09,2.19,.18,'cobalt')
    radius = .47
    arc = slide.shapes.add_shape(MSO_SHAPE.ARC, Inches(ox-radius), Inches(oy-radius),
                                 Inches(2*radius), Inches(2*radius))
    arc.adjustments[0] = (360-angle)*.6  # OOXML angle units: 60,000 per degree, scaled by 100,000.
    arc.adjustments[1] = 0
    arc.fill.background()
    arc.line.color.rgb = t.rgb('vermilion')
    arc.line.width = Pt(1.65)
    arc.shadow.inherit = False
    _text(slide,(x+1.38,y+.25,1.91,.38),'估计  span(Ûₖ)',13.5,'vermilion',True)
    _text(slide,(x+1.53,y+.78,1.65,.32),'θ_max⁽ᵁ⁾',14,'navy',font='math')
    _text(slide,(x+1.53,y+1.15,1.65,.45),f'{angle:.2f}°',21,'vermilion',True,font='en')
    _text(slide,(x+.36,y+2.29,2.83,.32),'真实  span(Uₖ)',13.5,'cobalt',True,CENTER)
    t.add_line(slide,x+3.36,y+.27,x+3.36,y+2.43)
    _text(slide,(x+3.54,y+.28,w-3.68,.38),'截断边界附近',15,'navy',True)
    _text(slide,(x+3.54,y+.77,w-3.68,.42),'σ₁₀ ≈ σ₁₁',20,'navy',True,font='math')
    _text(slide,(x+3.54,y+1.36,w-3.68,1.02),'两个方向携带的能量\n相近。即使方向偏转，\n重构误差也可能很小。',13.5)


def build_p12(slide, ctx):
    m = _metrics(ctx)
    c = m['climax']
    a = c['left_max_angle_deg']
    excess = c['excess_fro_pct']
    t.init_content_slide(slide, page=12, section='Part II · 核心反例与机理解析',
        title=f'全场核心发现：+{excess:.2f}% 超额误差下，主子空间偏转高达 {a:.2f}°',
        subtitle='同一次运行的两种评价：Frobenius 误差衡量整体重构，最大主夹角检验偏转最严重的方向。',
        source='来源：results/extended/subspace_angles.csv。右下为解析构造，不计入实验记录。',
        presenter='主讲：王文杰')
    box = t.grid_box(1,6,1.56,2.70)
    x,y,w,_ = box
    t.add_accent_card(slide,box,top_bar=False)
    run = f"Slow  ·  {c['matrix_shape'].replace('x','×')}  ·  q = {c['n_iter']}  ·  repeat = {c['repeat']}  ·  seed = {c['seed']}"
    _text(slide,(x+.1,y+.11,w-.2,.33),run,13.5,'navy',True,CENTER)
    t.add_line(slide,x+w/2,y+.56,x+w/2,y+2.04)
    for i,(value,label,detail,color) in enumerate([
            (f'+{excess:.2f}%','全局 Frobenius 误差：达标',f"R_F = {c['error_ratio']:.4f}",'cobalt'),
            (f'{a:.2f}°','主子空间偏转：几乎正交！',
             f"θ_max⁽ⱽ⁾ = {c['right_max_angle_deg']:.2f}°   R₂ = {c['spectral_error_ratio']:.3f}",'vermilion')]):
        left = x+i*w/2+.035
        width = w/2-.07
        _text(slide,(left,y+.52,width,.78),value,42,color,True,CENTER,'en')
        _text(slide,(left,y+1.33,width,.34),label,13.5,color,True,CENTER)
        _text(slide,(left,y+1.72,width,.33),detail,13,'body',False,CENTER,'math')
    t.add_line(slide,x+.15,y+2.15,x+w-.15,y+2.15)
    _text(slide,(x+.07,y+2.24,w-.14,.33),'其余 9 个主夹角仅 0.04°–16.34°，偏转高度集中在第 10 维截断边界',13,'muted',False,CENTER)
    _principal_diagram(slide,t.grid_box(7,6,1.56,2.70),a)

    box = t.grid_box(1,6,4.42,2.36)
    x,y,w,_ = box
    t.add_accent_card(slide,box,top_bar=False)
    independent = m['slow_q2_independent_max']['left_max_angle_deg']
    t.add_rich_paragraphs(slide,(x+.035,y+.08,w-.07,.40),[[
        ('Slow · q=2 ',10.5,'vermilion',True,'en'),
        ('全部 9 次运行实测夹角分布（排除共享',13,'navy',True,'cn'),
        (' seed=42 ',13,'navy',False,'math'), ('后仍达',13,'navy',True,'cn'),
        (f' {independent:.2f}°',13,'navy',False,'math'), ('）',13,'navy',True,'cn')]],
        align=CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1, space_after_pt=0, margin=(0,0,0,0))
    _chart(slide,(x+(w-6)/2,4.96,6,1.78),'p12_slow_q2_dist')
    box = t.grid_box(7,6,4.42,2.36)
    x,y,w,_ = box
    t.add_accent_card(slide,box,accent_key='vermilion',bg_key='vermilion_light')
    swap = m['analytical_swap_excess_pct']
    _text(slide,(x+.16,y+.14,w-.32,.37),'解析验证：交换第 10 与第 11 奇异方向',16,'vermilion',True)
    _text(slide,(x+.16,y+.57,w-.32,.32),f"200×100 Slow 的解析构造，σ₁₁ / σ₁₀ = {m['boundary_ratios']['slow']:.4f}。",13.5)
    _text(slide,(x+.16,y+.94,w-.32,.32),'用 (u₁₁, v₁₁) 替换 (u₁₀, v₁₀)，最大主夹角变为 90°。',13.5)
    _text(slide,(x+.16,y+1.32,w-.32,.36),f'重构超额误差仅 +{swap:.3f}%（R_F = {1+swap/100:.4f}）',14.5,'vermilion',True)
    t.add_line(slide,x+.16,y+1.78,x+w-.16,y+1.78,'vermilion_soft')
    _text(slide,(x+.16,y+1.86,w-.32,.38),'矩阵重构达标 ≠ 主奇异方向可靠恢复',16,'navy',True)


