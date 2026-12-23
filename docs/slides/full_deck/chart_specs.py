"""
Frozen Chart Asset Contract (Shared between Antigravity & Codex gpt-6.3-astra).

Every chart is rendered at its EXACT target inch size at 300 DPI so text sizes
remain physically consistent across all 15 slides with zero aspect distortion.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Dict

DECK_DIR = Path(__file__).resolve().parent
CHARTS_DIR = DECK_DIR / "assets" / "charts"
MANIFEST_PATH = CHARTS_DIR / "manifest.json"


@dataclass(frozen=True)
class ChartSpec:
    chart_id: str
    page: int
    filename: str
    width_in: float
    height_in: float
    dpi: int
    statistic: str
    description: str

    @property
    def width_px(self) -> int:
        return int(round(self.width_in * self.dpi))

    @property
    def height_px(self) -> int:
        return int(round(self.height_in * self.dpi))

    @property
    def path(self) -> Path:
        return CHARTS_DIR / self.filename


CHART_SPECS: Dict[str, ChartSpec] = {
    "p07_spectra_triptych": ChartSpec(
        chart_id="p07_spectra_triptych",
        page=7,
        filename="p07_spectra_triptych.png",
        width_in=12.23,
        height_in=3.35,
        dpi=300,
        statistic="analytical_singular_values_j1_to_30",
        description="3-panel shared-axis singular value spectra (Fast/Slow/Gap) with k=10.5 cutoff.",
    ),
    "p09_relative_error_triptych": ChartSpec(
        chart_id="p09_relative_error_triptych",
        page=9,
        filename="p09_relative_error_triptych.png",
        width_in=12.23,
        height_in=3.75,
        dpi=300,
        statistic="mean_relative_frobenius_error_over_3_repeats",
        description="3-panel relative Frobenius error convergence (Fast merged baseline, Slow/Gap matched colors).",
    ),
    "p10_excess_error_log": ChartSpec(
        chart_id="p10_excess_error_log",
        page=10,
        filename="p10_excess_error_log.png",
        width_in=7.05,
        height_in=4.75,
        dpi=300,
        statistic="max_excess_frobenius_pct_per_spectrum_q_display_floor_1e-10",
        description="Log-scale worst excess Frobenius error (%) vs true non-uniform q={0,1,2,3,5} with 1% line.",
    ),
    "p11_subspace_angles": ChartSpec(
        chart_id="p11_subspace_angles",
        page=11,
        filename="p11_subspace_angles.png",
        width_in=6.85,
        height_in=4.65,
        dpi=300,
        statistic="mean_of_run_max_left_principal_angles_deg_n9",
        description="3-spectrum mean maximum left principal angle (0-90 deg) vs true non-uniform q={0,1,2,3,5}.",
    ),
    "p12_slow_q2_dist": ChartSpec(
        chart_id="p12_slow_q2_dist",
        page=12,
        filename="p12_slow_q2_dist.png",
        width_in=6.00,
        height_in=1.78,
        dpi=300,
        statistic="individual_run_max_left_principal_angles_slow_q2_n9",
        description="Horizontal 9-run real angle dot-strip (0-90 deg) marking 82.40, 51.55, median 25.26, mean 33.64.",
    ),
    "p13_runtime_dumbbell": ChartSpec(
        chart_id="p13_runtime_dumbbell",
        page=13,
        filename="p13_runtime_dumbbell.png",
        width_in=6.75,
        height_in=4.55,
        dpi=300,
        statistic="primary_median_runtime_ms_q2_vs_exact_n9",
        description="Log-ms horizontal dumbbell chart comparing Dense Exact SVD vs RSVD q=2 across 3 sizes.",
    ),
    "p14_controlled_timing": ChartSpec(
        chart_id="p14_controlled_timing",
        page=14,
        filename="p14_controlled_timing.png",
        width_in=6.95,
        height_in=4.55,
        dpi=300,
        statistic="controlled_single_thread_median_and_iqr_ms_1000x800_fast_10_rounds",
        description="Controlled 1-thread OpenBLAS median+IQR curve on true q={0,1,2,3,5} axis highlighting q=2 (21.5x).",
    ),
}
