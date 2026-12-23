import numpy as np
import pytest

from src.exact_svd import exact_svd
from src.matrix_generator import generate_matrix


@pytest.mark.parametrize("m,n,k", [(60, 30, 10), (30, 60, 10), (25, 25, 25)])
@pytest.mark.parametrize("spectrum", ["fast", "slow", "gap"])
def test_exact_svd_matches_eckart_young_optimum(m, n, k, spectrum):
    A, sv = generate_matrix(m=m, n=n, spectrum=spectrum, seed=42)
    A_copy = A.copy()

    A_approx, U_k, S_k, Vt_k, rel_err, elapsed = exact_svd(A, k)

    # Input immutability
    np.testing.assert_array_equal(A, A_copy)

    # Output shapes
    assert A_approx.shape == (m, n)
    assert U_k.shape == (m, k)
    assert S_k.shape == (k,)
    assert Vt_k.shape == (k, n)

    # Orthonormality of singular vectors
    np.testing.assert_allclose(U_k.T @ U_k, np.eye(k), atol=1e-12)
    np.testing.assert_allclose(Vt_k @ Vt_k.T, np.eye(k), atol=1e-12)

    # Singular values non-negative and descending
    assert np.all(S_k >= 0)
    assert np.all(np.diff(S_k) <= 1e-12)

    # Reconstruction consistency
    np.testing.assert_allclose(A_approx, (U_k * S_k) @ Vt_k, rtol=1e-12, atol=1e-12)

    # Eckart-Young-Mirsky theoretical optimal relative Frobenius error
    opt_err = np.sqrt(np.sum(sv[k:] ** 2)) / np.linalg.norm(sv)
    assert np.isclose(rel_err, opt_err, rtol=1e-11, atol=1e-12)

    # Finite non-negative timing
    assert np.isfinite(elapsed) and elapsed >= 0.0


def test_exact_svd_rank_deficient_matrix():
    rng = np.random.default_rng(10)
    A = rng.standard_normal((40, 5)) @ rng.standard_normal((5, 30))
    A_approx, _, _, _, rel_err, _ = exact_svd(A, k=5)

    assert rel_err < 1e-12
    np.testing.assert_allclose(A_approx, A, rtol=1e-12, atol=1e-12)


@pytest.mark.parametrize("k", [0, -1, 21])
def test_exact_svd_invalid_k(k):
    A, _ = generate_matrix(m=30, n=20, spectrum="fast", seed=42)
    with pytest.raises(ValueError):
        exact_svd(A, k)
