"""Render the seven fixed-size, 300 dpi exhibits for the C05 slides."""
import json
from math import sqrt
from statistics import fmean

import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import NullLocator, ScalarFormatter
from PIL import Image

if __package__:
    from .chart_specs import CHART_SPECS, CHARTS_DIR, MANIFEST_PATH
    from .metrics import QS, SHAPES, SPECTRA, RSVD, load_all_metrics, primary_rows, singular_value
    from .ppt_theme import HEX
else:
    from chart_specs import CHART_SPECS, CHARTS_DIR, MANIFEST_PATH
    from metrics import QS, SHAPES, SPECTRA, RSVD, load_all_metrics, primary_rows, singular_value
    from ppt_theme import HEX

BLUE, RED, TEAL, GRAY, NAVY = (HEX[k] for k in ('cobalt', 'vermilion', 'teal', 'exact_gray', 'navy'))
COLORS = dict(zip(SPECTRA, (BLUE, RED, TEAL)))
NAMES = dict(zip(SPECTRA, ('Fast', 'Slow', 'Clear Gap')))
MARKS = dict(zip(SPECTRA, ('o', 's', 'D')))
LABEL = dict(fontsize=10.5, weight='bold')
STYLE = {
    'font.family': 'sans-serif', 'font.sans-serif': ['Microsoft YaHei', 'SimHei', 'Arial', 'DejaVu Sans'],
    'axes.unicode_minus': False, 'font.size': 10, 'text.color': HEX['ink'],
    'figure.facecolor': HEX['bg_light'], 'axes.facecolor': HEX['white'],
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': HEX['border'],
    'axes.axisbelow': True, 'axes.labelsize': 11, 'axes.labelcolor': NAVY,
    'axes.titlecolor': NAVY, 'axes.titlesize': 12, 'axes.titleweight': 'bold',
    'axes.titlepad': 9, 'xtick.color': HEX['body'], 'ytick.color': HEX['body'],
    'xtick.major.size': 0, 'ytick.major.size': 0, 'xtick.major.pad': 5, 'ytick.major.pad': 5,
    'axes.grid': True, 'axes.grid.axis': 'y', 'grid.color': '#E8EEF5',
    'legend.frameon': False, 'lines.linewidth': 1.9, 'lines.markersize': 6,
    'savefig.bbox': None, 'figure.autolayout': False, 'figure.constrained_layout.use': False,
}


def _q_axis(ax, band=False):
    ax.set(xlim=(-.24, 5.24), xticks=QS, xlabel='幂迭代次数 $q$')
    if band:
        ax.axvspan(1.81, 2.19, color=HEX['cobalt_light'], zorder=0)


def _legend(fig, handles, y=.997):
    fig.legend(handles=handles, loc='upper center', ncol=len(handles), bbox_to_anchor=(.51, y),
               columnspacing=1.7, handlelength=2.2, handletextpad=.6)


def _key(s):
    return Line2D([], [], color=COLORS[s], marker=MARKS[s], label=NAMES[s])


def _note(ax, xy, text, offset, color, align='left', leader=False):
    arrow = dict(arrowstyle='-', lw=.8, color=color, shrinkB=4) if leader else None
    ax.annotate(text, xy=xy, xytext=offset, textcoords='offset points', color=color,
                ha=align, va='center', arrowprops=arrow, **LABEL)


def spectra(fig, data):
    axes = fig.subplots(1, 3, sharey=True)
    fig.subplots_adjust(left=.066, right=.982, top=.855, bottom=.206, wspace=.12)
    titles = ('Fast 指数衰减', 'Slow 幂律衰减', 'Clear Gap 谱断崖')
    tails = ('每隔 5 项降至原值的 1/e', '长尾缓慢衰减', '第 11 项起恒为 0.1')
    j = range(1, 31)
    for ax, s, title, tail in zip(axes, SPECTRA, titles, tails):
        c = COLORS[s]
        ax.set(yscale='log', ylim=(1e-3, 1.8), xlim=(.5, 30.5), xticks=[1, 5, 10, 15, 20, 25, 30],
               xlabel='奇异值序号 $j$', title=title)
        ax.yaxis.set_minor_locator(NullLocator())
        ax.axvspan(.5, 10.5, color=c, alpha=.075, lw=0)
        ax.axvline(10.5, color=GRAY, ls='--', lw=1.1)
        ax.plot(j, [singular_value(s, i) for i in j], color=c, marker='o', ms=3.4)
        ax.text(5.5, .0018, '前 10 项', color=NAVY, ha='center', fontsize=10)
        y = .82 if s == 'fast' else .32
        ax.text(.67, y, r'$\sigma_{11}/\sigma_{10}$ = ' + f"{data['boundary_ratios'][s]:.4f}",
                transform=ax.transAxes, ha='center', color=c, **LABEL)
        ax.text(.67, y-.14, tail, transform=ax.transAxes, ha='center', color=HEX['body'])
    axes[0].set_ylabel(r'奇异值 $\sigma_j$（对数刻度）')


def relative(fig, data):
    axes = fig.subplots(1, 3)
    fig.subplots_adjust(left=.068, right=.982, top=.785, bottom=.18, wspace=.245)
    rows = [r for r in primary_rows() if r['algorithm'] == RSVD]
    styles = [(NAVY, 'o', '-'), (BLUE, 's', (0, (5, 1.6, 1, 1.6))), (TEAL, '^', ':')]
    limits = ((.128, .177), (.634, .911), (.235, .889))
    for ax, s, lim in zip(axes, SPECTRA, limits):
        _q_axis(ax, band=True)
        ax.set_ylim(*lim)
        ax.set_title(NAMES[s], color=COLORS[s])
        for i, (shape, (color, marker, ls)) in enumerate(zip(SHAPES, styles)):
            group = [r for r in rows if (r['spectrum'], r['matrix_shape']) == (s, shape)]
            values = [fmean(r['relative_error'] for r in group if r['n_iter'] == q) for q in QS]
            if s != 'fast' or i == 0:
                ax.axhline(data['optimal_error'][s, shape], ls='--', lw=1.35,
                           color=GRAY if s == 'fast' else color, alpha=.8)
            ax.plot(QS, values, color=color, marker=marker, ms=7-i*1.5, mfc='white', mew=1.35,
                    ls=ls, lw=1.7, label=shape.replace('x', '×'))
    axes[0].set_ylabel(r'相对 Frobenius 误差 $E_{\mathrm{rel}}$')
    axes[0].text(4.88, .1385, r'$E_{\mathrm{opt}}$ = '+f"{data['optimal_error']['fast', SHAPES[0]]:.4f}",
                 color=GRAY, ha='right', **LABEL)
    _legend(fig, [*axes[0].lines[1:], Line2D([], [], ls='--', color=GRAY,
            label=r'Exact $E_{\mathrm{opt}}$（Fast 三条重合，其余与规模同色）')])


def excess(fig, data):
    ax = fig.subplots()
    fig.subplots_adjust(left=.155, right=.967, top=.885, bottom=.225)
    _q_axis(ax)
    floor = 1e-10
    ax.set(yscale='log', ylim=(2.6e-11, 350), yticks=[10.**i for i in range(-10, 3, 2)],
           ylabel=r'最坏超额误差 $\max\,100(R_F-1)$（%）')
    ax.yaxis.set_minor_locator(NullLocator())
    ax.axhline(1, color=NAVY, lw=1.35, ls='--')
    ax.text(5.13, 2.5, r'1% 达标线  $R_F = 1.01$', ha='right', color=NAVY, **LABEL)
    worst = data['worst_excess_pct']
    for s in SPECTRA:
        raw = [worst[s, q] for q in QS]
        shown = [max(v, floor) for v in raw]
        ax.plot(QS, shown, color=COLORS[s], marker=MARKS[s],
                markevery=[i for i,v in enumerate(raw) if v >= floor])
        for q, v in zip(QS, raw):
            if v < floor:
                ax.plot(q, floor, marker='v', ms=8, color=COLORS[s], mfc='white', mew=1.7)
    _note(ax, (2, worst['slow', 2]), f"Slow  {worst['slow', 2]:.3f}%", (11,-15), RED)
    _note(ax, (2, worst['fast', 2]), f"Fast  {worst['fast', 2]:.4f}%", (14,-1), BLUE)
    _note(ax, (2, worst['gap', 2]), r'Gap  <$10^{-5}$%', (13, 4), TEAL)
    _legend(fig, [_key(s) for s in SPECTRA])
    fig.text(.51, .028, '注：空心下三角表示 '+r'$<10^{-10}$'+'%（绘图截断下限，原始统计未截断）',
             ha='center', color=HEX['body'], fontsize=9.5)


def angles(fig, data):
    ax = fig.subplots()
    fig.subplots_adjust(left=.135, right=.962, top=.88, bottom=.17)
    _q_axis(ax)
    ax.set(ylim=(0,90), yticks=range(0,91,15), ylabel=r'最大左主夹角均值 $\bar{\theta}_{\max}^{(U)}$（°）')
    a = data['angle_summary_by_spec_q']
    for q in QS:
        row = a['slow', q]
        ax.vlines(q, row['min'], row['max'], lw=1.4, color=HEX['vermilion_soft'])
        ax.plot(q, row['max'], 'o', mfc='white', mec=RED, mew=1.5)
    for s in SPECTRA:
        ax.plot(QS, [a[s,q]['mean'] for q in QS], color=COLORS[s], marker=MARKS[s],
                ms=7 if s=='fast' else 5.5, clip_on=False, mfc='white' if s=='fast' else COLORS[s])
    _legend(fig, [*[_key(s) for s in SPECTRA], Line2D([], [], marker='o', ls='', mec=RED,
            mfc='white', label='Slow 最大值')])
    for q, offset, align in [(2, (9, 0), 'left'), (5, (-5, 13), 'right')]:
        v = a['slow', q]['max']
        _note(ax, (q,v), ('Slow max = ' if q==2 else '') + f'{v:.2f}°', offset, RED, align)
    for s, offset, align in [('slow',(5, 13),'left'), ('fast',(-13, 27),'right'), ('gap',(8, 19),'left')]:
        v = a[s,2]['mean']
        _note(ax, (2,v), f"{s.title()}  {v:.{3 if s=='gap' else 2}f}°", offset, COLORS[s], align, s!='slow')


def strip(fig, data):
    ax = fig.subplots()
    fig.subplots_adjust(left=.197, right=.956, top=.775, bottom=.245)
    ax.set(xlim=(0,90), ylim=(0,1), xticks=range(0,91,15), yticks=[.7,.3],
           yticklabels=['seed 42', 'seed 43 / 44'])
    ax.set_xticklabels([f'{n}°' for n in range(0,91,15)])
    ax.tick_params(axis='both', labelsize=9.5)
    a = data['angle_summary_q2']['slow']
    for field, label, align, shift, color in [('median','中位数','right',-1,NAVY), ('mean','均值','left',1,RED)]:
        v = a[field]
        ax.axvline(v, ls='--', lw=1.1, color=color, alpha=.8)
        ax.text(v+shift, 1.09, f'{label} {v:.2f}°', ha=align, va='bottom', fontsize=10, color=color)
    for r in data['slow_q2_runs']:
        v, seed = r['left_max_angle_deg'], r['seed']
        # Give seeds 43 and 44 their own small vertical offsets; never jitter the angle.
        y = {42:.7, 43:.21, 44:.40}[seed]
        if r['matrix_shape']=='500x300' and seed != 42:
            y = .4 if seed == 43 else .21
        ax.plot(v, y, 'D' if seed==42 else 'o', color=RED if seed==42 else BLUE,
                mec='white', mew=.85, ms=7.5, zorder=4)
        if v in (a['max'], data['slow_q2_independent_max']['left_max_angle_deg']):
            text = f"{v:.2f}° ({r['matrix_shape'].replace('x','×')}, seed {seed})"
            _note(ax, (v,y), text, (-9, 3) if seed==42 else (6,-11), RED if seed==42 else BLUE,
                  'right' if seed==42 else 'left')


def runtime(fig, data):
    ax = fig.subplots()
    fig.subplots_adjust(left=.195, right=.967, top=.785, bottom=.17)
    ax.set(xscale='log', xlim=(.73,1950), ylim=(-.47,2.64), yticks=[2,1,0],
           yticklabels=[m.replace('x','×') for m in SHAPES], xticks=[1,3,10,30,100,300,1000],
           xlabel='运行时间中位数（ms，对数刻度）')
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.xaxis.set_minor_locator(NullLocator())
    ax.grid(False,axis='y')
    ax.grid(True,axis='x')
    for y, shape in zip((2,1,0), SHAPES):
        r = data['primary_runtime_q2'][shape]
        lo, hi = r['rsvd_median_ms'], r['exact_median_ms']
        ax.plot([lo,hi],[y,y], lw=4, color=HEX['cobalt_mid'], solid_capstyle='round')
        for v, color in [(lo,BLUE),(hi,GRAY)]:
            ax.plot(v,y,'o',color=color,ms=10,mec='white',mew=1)
            _note(ax,(v,y),f'{v:.2f} ms',(0,16),color,'center')
        ax.text(sqrt(lo*hi), y, f"{r['speedup']:.1f}×", color='white', ha='center', va='center',
                bbox=dict(boxstyle='round,pad=.32', facecolor=NAVY, edgecolor='none'), **LABEL)
    fig.text(.5,.935,'主实验全谱中位数 (n=9/组；Exact 为 LAPACK _gesdd 经济 SVD)',ha='center',color=NAVY,fontsize=11)
    _legend(fig, [Line2D([],[],color=c,ls='',marker='o',ms=8,label=label)
                  for c,label in [(BLUE,'RSVD  q = 2'),(GRAY,'Dense Exact SVD')]], .92)


def controlled(fig, data):
    ax = fig.subplots()
    fig.subplots_adjust(left=.13, right=.96, top=.868, bottom=.175)
    _q_axis(ax, band=True)
    ax.set(xlim=(-.42,5.42), yscale='log', ylim=(2,300), yticks=[2,4,8,16,32,64,128,256],
           ylabel='运行时间（ms，对数刻度）')
    ax.yaxis.set_major_formatter(ScalarFormatter())
    ax.yaxis.set_minor_locator(NullLocator())
    c = data['controlled_1000x800']
    exact = c['exact_median_ms']
    ax.axhspan(c['exact_q25_ms'],c['exact_q75_ms'],color=GRAY,alpha=.22)
    ax.axhline(exact, color=GRAY, lw=1.7, ls='--')
    _note(ax,(5.25, exact),f'Exact  {exact:.2f} ms',(0,-14),GRAY,'right')
    rows = c['by_q']
    v = [rows[q]['median_ms'] for q in QS]
    bounds = [[abs(rows[q][field]-rows[q]['median_ms']) for q in QS] for field in ('q25_ms','q75_ms')]
    ax.errorbar(QS, v, yerr=bounds, fmt='o-', color=BLUE, capsize=6, capthick=1.3, ms=5)
    for q, val in zip(QS, v):
        if q != 2:
            _note(ax,(q,val),f'{val:.2f} ms',(0,-16),BLUE,'center')
    ax.plot(2,v[2],'o',color=BLUE,ms=9,mec='white',mew=1)
    r = rows[2]
    ax.annotate(f"q = 2     {v[2]:.2f} ms     {r['speedup']:.1f}×\nIQR  {r['q25_ms']:.2f}–{r['q75_ms']:.2f} ms",
                xy=(2,v[2]),xytext=(2,39), color=NAVY, ha='center',va='center',linespacing=1.55,
                bbox=dict(fc=HEX['cobalt_light'], ec=HEX['cobalt_mid'], boxstyle='round,pad=.55'),
                arrowprops=dict(arrowstyle='-',lw=1,color=BLUE,shrinkB=6), **LABEL)
    ax.set_title('OpenBLAS 单线程  ·  1000×800 Fast  ·  预热 2 次，随机顺序 10 轮',fontsize=11.5,pad=13)
    ax.text(5.23, 2.38, 'RSVD 中位数与四分位区间',ha='right',color=BLUE,fontsize=10)


DRAW = {7:spectra, 9:relative, 10:excess, 11:angles, 12:strip, 13:runtime, 14:controlled}


def build_charts():
    data = load_all_metrics()
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {}
    with mpl.rc_context(STYLE):
        for key, spec in CHART_SPECS.items():
            fig = plt.figure(figsize=(spec.width_in, spec.height_in), dpi=spec.dpi)
            try:
                DRAW[spec.page](fig, data)
                fig.savefig(spec.path, dpi=spec.dpi, facecolor=fig.get_facecolor())
            finally:
                plt.close(fig)
            with Image.open(spec.path) as image:
                width, height = image.size
                assert image.size == (spec.width_px, spec.height_px), (key, image.size)
                image.verify()
            manifest[key] = dict(path=str(spec.path), width_px=width, height_px=height,
                                 dpi=spec.dpi, statistic=spec.statistic)
            print(key, width, height, spec.dpi, 'dpi')
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    return manifest


if __name__ == '__main__':
    build_charts()

