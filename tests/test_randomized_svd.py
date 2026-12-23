import numpy as np
import pytest
from scipy.linalg import subspace_angles

from src.exact_svd import exact_svd
from src.matrix_generator import generate_matrix
from src.power_iteration import power_iteration
from src.randomized_svd import randomized_svd


@pytest.mark.parametrize("m,n", [(80, 40), (40, 80)])
@pytest.mark.parametrize("n_iter", [0, 1, 2])
def test_randomized_svd_structure_and_orthonormality(m, n, n_iter):
    A, _ = generate_matrix(m=m, n=n, spectrum="fast", seed=42)
    A_copy = A.copy()
    k = 10

    A_approx, U_k, S_k, Vt_k, rel_err, elapsed = randomized_svd(
        A, k=k, oversampling=5, n_iter=n_iter, seed=100
    )

    np.testing.assert_array_equal(A, A_copy)
    assert A_approx.shape == (m, n)
    assert U_k.shape == (m, k)
    assert S_k.shape == (k,)
    assert Vt_k.shape == (k, n)

    np.testing.assert_allclose(U_k.T @ U_k, np.eye(k), atol=1e-12)
    np.testing.assert_allclose(Vt_k @ Vt_k.T, np.eye(k), atol=1e-12)
    assert np.all(S_k >= 0)
    assert np.all(np.diff(S_k) <= 1e-12)
    np.testing.assert_allclose(A_approx, (U_k * S_k) @ Vt_k, rtol=1e-12, atol=1e-12)
    assert np.isfinite(rel_err) and rel_err >= 0.0
    assert np.isfinite(elapsed) and elapsed >= 0.0


@pytest.mark.parametrize("n_iter", [0, 1, 2])
def test_randomized_svd_matches_power_iteration_module(n_iter):
    """Verify randomized_svd internal range finder matches src/power_iteration.py."""
    A, _ = generate_matrix(m=100, n=50, spectrum="slow", seed=42)
    k, oversampling, seed = 10, 5, 77

    A_approx, _, S_k, _, rel_err, _ = randomized_svd(
        A, k=k, oversampling=oversampling, n_iter=n_iter, seed=seed
    )

    Q = power_iteration(A, l=k + oversampling, n_iter=n_iter, seed=seed)
    B = Q.T @ A
    Ub, S, Vt = np.linalg.svd(B, full_matrices=False)
    U = Q @ Ub
    A_manual = (U[:, :k] * S[:k]) @ Vt[:k, :]
    err_manual = np.linalg.norm(A - A_manual, ord="fro") / np.linalg.norm(A, ord="fro")

    np.testing.assert_allclose(A_approx, A_manual, rtol=1e-13, atol=1e-13)
    np.testing.assert_allclose(S_k, S[:k], rtol=1e-13, atol=1e-13)
    assert np.isclose(rel_err, err_manual, rtol=1e-13, atol=1e-13)


@pytest.mark.parametrize("spectrum", ["fast", "gap"])
def test_randomized_svd_accuracy_with_power_iteration(spectrum):
    A, sv = generate_matrix(m=150, n=80, spectrum=spectrum, seed=42)
    k = 10
    _, U_exact, _, _, exact_err, _ = exact_svd(A, k)
    _, U_rand, _, _, rand_err, _ = randomized_svd(
        A, k=k, oversampling=5, n_iter=2, seed=123
    )

    ratio = rand_err / exact_err
    # Allow tiny float64 rounding below 1.0 (e.g. 0.9999999999999998)
    assert ratio >= 1.0 - 1e-12
    assert ratio <= 1.01

    # On fast/gap with q=2, leading subspace should also be tightly aligned
    max_angle_deg = np.degrees(np.max(subspace_angles(U_exact, U_rand)))
    assert max_angle_deg < 1.0


def test_randomized_svd_boundary_oversampling_and_full_rank():
    A, _ = generate_matrix(m=40, n=20, spectrum="slow", seed=42)

    # oversampling = 0
    A_approx0, U0, S0, Vt0, err0, _ = randomized_svd(
        A, k=10, oversampling=0, n_iter=1, seed=10
    )
    assert A_approx0.shape == A.shape
    assert U0.shape == (40, 10) and S0.shape == (10,) and Vt0.shape == (10, 20)
    assert np.isfinite(err0)

    # k + oversampling > min(m, n) should clamp l to min(m, n)
    _, _, _, _, err_clamped, _ = randomized_svd(
        A, k=15, oversampling=20, n_iter=0, seed=10
    )
    _, _, _, _, exact_err, _ = exact_svd(A, k=15)
    assert np.isclose(err_clamped, exact_err, rtol=1e-11, atol=1e-12)

    # Full rank k == min(m, n)
    A_full, _, _, _, err_full, _ = randomized_svd(
        A, k=20, oversampling=5, n_iter=0, seed=10
    )
    assert err_full < 1e-12
    np.testing.assert_allclose(A_full, A, rtol=1e-11, atol=1e-12)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"k": 0, "oversampling": 5, "n_iter": 0},
        {"k": 21, "oversampling": 5, "n_iter": 0},
        {"k": 5, "oversampling": -1, "n_iter": 0},
        {"k": 5, "oversampling": 5, "n_iter": -1},
    ],
)
def test_randomized_svd_invalid_inputs(kwargs):
    A, _ = generate_matrix(m=30, n=20, spectrum="fast", seed=42)
    with pytest.raises(ValueError):
        randomized_svd(A, **kwargs)
