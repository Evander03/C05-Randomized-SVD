from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image

import experiments.run_experiments as run_exp
from src.matrix_generator import generate_matrix


REPO_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = REPO_ROOT / "results" / "data" / "experiment_results.csv"
FIG_DIR = REPO_ROOT / "results" / "figures"


def test_committed_experiment_csv_integrity():
    assert CSV_PATH.exists(), "Committed experiment_results.csv is missing."
    df = pd.read_csv(CSV_PATH)

    expected_cols = [
        "spectrum",
        "matrix_shape",
        "algorithm",
        "n_iter",
        "repeat",
        "relative_error",
        "optimal_error",
        "error_ratio",
        "time_seconds",
    ]
    assert list(df.columns) == expected_cols
    assert len(df) == 162
    assert df.isna().sum().sum() == 0

    key_cols = ["spectrum", "matrix_shape", "algorithm", "n_iter", "repeat"]
    assert df.duplicated(subset=key_cols).sum() == 0

    # Verify exact Cartesian product of all 162 expected experiment keys
    expected_keys = {
        (spectrum, shape, algorithm, q, repeat)
        for spectrum in ("fast", "slow", "gap")
        for shape in ("200x100", "500x300", "1000x800")
        for algorithm, q_values in [
            ("Exact SVD", [0]),
            ("Randomized SVD", [0, 1, 2, 3, 5]),
        ]
        for q in q_values
        for repeat in (1, 2, 3)
    }
    actual_keys = set(
        df[key_cols].itertuples(index=False, name=None)
    )
    assert actual_keys == expected_keys

    # Independent verification of analytical optimal_error for all 9 matrices
    for spectrum in ("fast", "slow", "gap"):
        for m, n in ((200, 100), (500, 300), (1000, 800)):
            _, sv = generate_matrix(m=m, n=n, spectrum=spectrum, seed=42)
            expected_opt = np.sqrt(np.sum(sv[10:] ** 2)) / np.linalg.norm(sv)
            sub = df[(df["spectrum"] == spectrum) & (df["matrix_shape"] == f"{m}x{n}")]
            np.testing.assert_allclose(sub["optimal_error"], expected_opt, rtol=1e-12, atol=1e-12)

    # Internal consistency: error_ratio == relative_error / optimal_error
    recomputed_ratio = df["relative_error"] / df["optimal_error"]
    np.testing.assert_allclose(df["error_ratio"], recomputed_ratio, rtol=1e-12, atol=1e-12)

    # Exact SVD matches theoretical optimal error
    exact_df = df[df["algorithm"] == "Exact SVD"]
    assert len(exact_df) == 27
    np.testing.assert_allclose(exact_df["error_ratio"], 1.0, rtol=1e-12, atol=1e-12)

    # Randomized SVD error ratios >= 1 within floating-point rounding tolerance
    rand_df = df[df["algorithm"] == "Randomized SVD"]
    assert len(rand_df) == 135
    assert (rand_df["error_ratio"] >= 1.0 - 1e-12).all()

    # Timing sanity (finite, non-negative; never assert brittle cross-machine speedups)
    assert np.isfinite(df["time_seconds"]).all()
    assert (df["time_seconds"] >= 0.0).all()


def test_committed_figures_decode_cleanly():
    for name in ("relative_error.png", "running_time.png"):
        p = FIG_DIR / name
        assert p.exists(), f"Missing figure: {p}"
        with Image.open(p) as img:
            img.verify()
        with Image.open(p) as img:
            w, h = img.size
            assert w >= 1000 and h >= 400


def test_experiment_pipeline_smoke_in_temp_dir(tmp_path, monkeypatch):
    """Run a tiny end-to-end pipeline in tmp_path without touching repo results/."""
    monkeypatch.setattr(run_exp, "ROOT", tmp_path)
    monkeypatch.setattr(run_exp, "SPECTRUM_TYPES", ["fast", "gap"])
    monkeypatch.setattr(run_exp, "MATRIX_SHAPES", [(40, 20)])
    monkeypatch.setattr(run_exp, "POWER_ITERATIONS", [0, 2])
    monkeypatch.setattr(run_exp, "NUM_REPEATS", 2)

    run_exp.run_experiments()

    out_csv = tmp_path / "results" / "data" / "experiment_results.csv"
    assert out_csv.exists()
    df = pd.read_csv(out_csv)
    assert len(df) == 12
    assert df.isna().sum().sum() == 0
