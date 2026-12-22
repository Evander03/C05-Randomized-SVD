"""Shared, validated statistics for the C05 presentation (no experiment reruns)."""
import csv
import json
import math
from itertools import product
from pathlib import Path
from statistics import fmean, median
from typing import Optional

ROOT = Path(__file__).resolve().parents[3]
SPECTRA = ('fast', 'slow', 'gap')
SHAPES = ('200x100', '500x300', '1000x800')
QS = (0, 1, 2, 3, 5)
EXACT, RSVD = 'Exact SVD', 'Randomized SVD'


def singular_value(spectrum, j):
    """One-based analytical spectra from src/matrix_generator.py."""
    if spectrum == 'fast':
        return math.exp(-(j - 1) / 5)
    if spectrum == 'slow':
        return j ** -0.5
    if spectrum == 'gap':
        return 1.0 if j <= 10 else 0.1
    raise ValueError(spectrum)


def _rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for row in csv.DictReader(stream):
            for k, v in row.items():
                if k in ('repeat', 'n_iter', 'seed', 'rounds'):
                    row[k] = int(v)
                elif k not in ('matrix_shape', 'spectrum', 'algorithm'):
                    row[k] = float(v)
                    assert math.isfinite(row[k]), (path, k, v)
            yield row


def primary_rows(root=ROOT):
    return list(_rows(root / 'results/data/experiment_results.csv'))


def _index(rows, qs):
    index = {(r['spectrum'], r['matrix_shape'], r['n_iter'], r['repeat']): r for r in rows}
    expected = set(product(SPECTRA, SHAPES, qs, (1, 2, 3)))
    assert len(index) == len(rows) and index.keys() == expected, 'Missing or duplicate runs'
    return index


def _timings(root, exact, randomized):
    primary = {}
    for shape in SHAPES:
        def runtime(rows, q):
            times = [r['time_seconds'] for r in rows if r['matrix_shape'] == shape and r['n_iter'] == q]
            assert len(times) == 9 and min(times) > 0
            return 1000 * median(times)
        a, b = runtime(exact, 0), runtime(randomized, 2)
        primary[shape] = dict(exact_median_ms=a, rsvd_median_ms=b, speedup=a / b)
    assert abs(primary['1000x800']['speedup'] - 23.897) < 0.05

    folder = root / 'results/controlled'
    env = json.loads((folder / 'environment.json').read_text(encoding='utf-8-sig'))
    assert (env['warmups'], env['rounds'], env['spectrum']) == (2, 10, 'fast')
    assert any(b['internal_api'] == 'openblas' and b['num_threads'] == 1 for b in env['blas_active'])
    rows = [r for r in _rows(folder / 'timing_summary.csv')
            if r['matrix_shape'] == '1000x800' and r['spectrum'] == 'fast']
    times = {r['n_iter']: r for r in rows}
    assert len(rows) == 6 and times.keys() == {-1, *QS}
    for q, r in times.items():
        assert r['algorithm'] == (EXACT if q == -1 else RSVD) and r['rounds'] == env['rounds']
        assert 0 < r['q25_ms'] <= r['median_ms'] <= r['q75_ms']
        assert math.isclose(r['speedup_vs_exact_median'], times[-1]['median_ms'] / r['median_ms'])
    fields = ('median_ms', 'q25_ms', 'q75_ms')
    by_q = {q: {**{k: times[q][k] for k in fields}, 'speedup': times[q]['speedup_vs_exact_median']}
            for q in QS}
    assert abs(by_q[2]['speedup'] - 21.45) < 0.05
    controlled = {'exact_' + k: times[-1][k] for k in fields}
    return primary, dict(controlled, by_q=by_q, env=env)


def load_all_metrics(repo_root: Optional[Path] = None) -> dict:
    root = Path(repo_root) if repo_root is not None else ROOT
    rows = primary_rows(root)
    exact = [r for r in rows if r['algorithm'] == EXACT]
    randomized = [r for r in rows if r['algorithm'] == RSVD]
    assert (len(rows), len(exact), len(randomized)) == (162, 27, 135)
    baseline = _index(exact, (0,))
    runs = _index(randomized, QS)
    angles = _index(list(_rows(root / 'results/extended/subspace_angles.csv')), QS)
    opt = {(s, m): baseline[s, m, 0, 1]['optimal_error'] for s, m in product(SPECTRA, SHAPES)}
    for r in rows:
        assert math.isclose(r['optimal_error'], opt[r['spectrum'], r['matrix_shape']])
        assert math.isclose(r['relative_error'] / r['optimal_error'], r['error_ratio'])
    for key, r in angles.items():
        assert r['seed'] == 41 + r['repeat']
        assert math.isclose(r['error_ratio'], runs[key]['error_ratio'], abs_tol=1e-10)
        assert math.isclose(r['excess_fro_pct'], 100 * (r['error_ratio'] - 1), abs_tol=1e-10)
        assert 0 <= r['left_max_angle_deg'] <= 90

    passed, worst, summaries = {}, {}, {}
    for s, q in product(SPECTRA, QS):
        keys = [(s, m, q, i) for m, i in product(SHAPES, (1, 2, 3))]
        ratios = [runs[k]['error_ratio'] for k in keys]
        passed[s, q] = sum(x <= 1.01 for x in ratios)
        worst[s, q] = max(100 * (x - 1) for x in ratios)
        a = [angles[k]['left_max_angle_deg'] for k in keys]
        summaries[s, q] = dict(mean=fmean(a), max=max(a), median=median(a), min=min(a))
    counts = {q: sum(passed[s, q] for s in SPECTRA) for q in QS}
    assert counts == {0: 0, 1: 21, 2: 27, 3: 27, 5: 27}
    q2 = {s: summaries[s, 2] for s in SPECTRA}
    for k, v in {'max': 82.402149, 'mean': 33.644212, 'median': 25.261909}.items():
        assert abs(q2['slow'][k] - v) < 1e-3, (k, q2['slow'][k])

    fields = ('matrix_shape', 'repeat', 'seed', 'excess_fro_pct', 'left_max_angle_deg', 'error_ratio')
    slow = [{k: r[k] for k in fields} for r in angles.values()
            if r['spectrum'] == 'slow' and r['n_iter'] == 2]
    slow.sort(key=lambda r: r['left_max_angle_deg'], reverse=True)
    independent = [r for r in slow if r['seed'] != 42]
    assert len(independent) == 6 and len(slow) == 9
    peak = {k: v for k, v in independent[0].items() if k != 'repeat'}
    peak['min_angle_deg'] = independent[-1]['left_max_angle_deg']
    assert abs(peak['left_max_angle_deg'] - 51.548830) < 1e-3
    case = angles['slow', '200x100', 2, 1]
    assert case['left_max_angle_deg'] == q2['slow']['max']
    climax = {k: case[k] for k in (*fields, 'spectrum', 'n_iter', 'right_max_angle_deg', 'spectral_error_ratio')}
    boundary = {s: singular_value(s, 11) / singular_value(s, 10) for s in SPECTRA}
    # For slow, sigma_j squared = 1/j. Exchange one retained term with the first tail term.
    swap = 100 * (math.sqrt(1 + (1/10 - 1/11) / math.fsum(1/j for j in range(11, 101))) - 1)
    assert abs(swap - 0.201066) < 1e-4
    primary, controlled = _timings(root, exact, randomized)
    return dict(total_records=len(rows), exact_records=len(exact), rsvd_records=len(randomized),
                pass_counts_by_q=counts, pass_counts_by_spec_q=passed, boundary_ratios=boundary,
                energy_retention={k: 100 * (1 - v**2) for k, v in opt.items()}, optimal_error=opt,
                worst_excess_pct=worst, angle_summary_q2=q2, angle_summary_by_spec_q=summaries,
                climax=climax, slow_q2_runs=slow, slow_q2_independent_max=peak,
                analytical_swap_excess_pct=swap, primary_runtime_q2=primary, controlled_1000x800=controlled)


if __name__ == '__main__':
    metrics = load_all_metrics()
    assert len(metrics) == 17
    for name, value in metrics.items():
        if name != 'slow_q2_runs':
            print(name, value)
    print('Verified all 17 fields, including', len(metrics['slow_q2_runs']), 'Slow q=2 runs.')
