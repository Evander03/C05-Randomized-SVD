from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image
from scipy.linalg import subspace_angles

from src.exact_svd import exact_svd
from src.matrix_generator import generate_matrix
from src.randomized_svd import randomized_svd


REPO_ROOT = Path(__file__).resolve().parent.parent
ORIG_CSV = REPO_ROOT / "results" / "data" / "experiment_results.csv"
EXT_CSV = REPO_ROOT / "results" / "extended" / "subspace_angles.csv"
EXT_FIG = REPO_ROOT / "results" / "extended" / "subspace_vs_frobenius.png"


def test_subspace_angles_csv_integrity_and_alignment():
    assert EXT_CSV.exists(), "Extended subspace_angles.csv is missing."
    df_ext = pd.read_csv(EXT_CSV)
    df_orig = pd.read_csv(ORIG_CSV)
    df_orig_rsvd = df_orig[df_orig["algorithm"] == "Randomized SVD"]

    assert len(df_ext) == 135
    assert df_ext.isna().sum().sum() == 0

    key_cols = ["spectrum", "matrix_shape", "n_iter", "repeat"]
    assert df_ext.duplicated(subset=key_cols).sum() == 0

    merged = df_orig_rsvd.merge(df_ext, on=key_cols, suffixes=("_orig", "_ext"))
    assert len(merged) == 135
    np.testing.assert_allclose(
        merged["error_ratio_orig"], merged["error_ratio_ext"], rtol=1e-12, atol=1e-12
    )

    # Mathematical bounds on principal angles and spectral norm error ratio
    assert (df_ext["spectral_error_ratio"] >= 1.0 - 1e-12).all()
    assert ((df_ext["left_max_angle_deg"] >= 0.0) & (df_ext["left_max_angle_deg"] <= 90.0)).all()
    assert ((df_ext["right_max_angle_deg"] >= 0.0) & (df_ext["right_max_angle_deg"] <= 90.0)).all()
    np.testing.assert_allclose(
        df_ext["sin_left_max_angle"],
        np.sin(np.radians(df_ext["left_max_angle_deg"])),
        rtol=1e-12,
        atol=1e-12,
    )


def test_slow_decay_counterexamples_regression():
    """Protect key slow-decay findings: 82.40 deg (run 1) and 51.55 deg (independent seed 44)."""
    # 1) Primary counterexample: 200x100 slow, q=2, seed=42
    A1, _ = generate_matrix(m=200, n=100, spectrum="slow", seed=42)
    _, U_ex1, _, _, opt1, _ = exact_svd(A1, 10)
    _, U_rn1, _, _, err1, _ = randomized_svd(A1, k=10, oversampling=5, n_iter=2, seed=42)
    ratio1 = err1 / opt1
    angle1 = np.degrees(np.max(subspace_angles(U_ex1, U_rn1)))
    assert 1.0 - 1e-12 <= ratio1 <= 1.01
    assert angle1 > 80.0

    # 2) Independent-seed check (excluding shared seed=42): 1000x800 slow, q=2, seed=44
    A2, _ = generate_matrix(m=1000, n=800, spectrum="slow", seed=42)
    _, U_ex2, _, _, opt2, _ = exact_svd(A2, 10)
    _, U_rn2, _, _, err2, _ = randomized_svd(A2, k=10, oversampling=5, n_iter=2, seed=44)
    ratio2 = err2 / opt2
    angle2 = np.degrees(np.max(subspace_angles(U_ex2, U_rn2)))
    assert 1.0 - 1e-12 <= ratio2 <= 1.01
    assert angle2 > 50.0


def test_extended_subspace_figure_decodes():
    assert EXT_FIG.exists()
    with Image.open(EXT_FIG) as img:
        img.verify()
    with Image.open(EXT_FIG) as img:
        w, h = img.size
        assert w >= 1200 and h >= 600
