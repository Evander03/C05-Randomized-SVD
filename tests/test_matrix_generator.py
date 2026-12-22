import numpy as np
import pytest

from src.matrix_generator import generate_matrix


@pytest.mark.parametrize(
    "m,n",
    [
        (40, 20),  # tall
        (25, 25),  # square
        (20, 40),  # wide
    ],
)
@pytest.mark.parametrize("spectrum", ["fast", "slow", "gap"])
def test_generate_matrix_shape_and_spectrum(m, n, spectrum):
    A, sv = generate_matrix(m=m, n=n, spectrum=spectrum, seed=123)
    rank = min(m, n)

    assert A.shape == (m, n)
    assert sv.shape == (rank,)
    assert A.dtype == np.float64

    computed_sv = np.linalg.svd(A, compute_uv=False)
    # Use absolute tolerance alongside relative tolerance because fast-decay
    # tail singular values can approach float64 precision floor.
    np.testing.assert_allclose(computed_sv, sv, rtol=1e-10, atol=1e-12)

    # Frobenius norm identity: ||A||_F^2 == sum(sigma_i^2)
    assert np.isclose(
        np.linalg.norm(A, ord="fro") ** 2,
        np.sum(sv ** 2),
        rtol=1e-12,
        atol=1e-12,
    )


def test_generate_matrix_exact_formulas():
    rank = 30
    _, sv_fast = generate_matrix(m=50, n=rank, spectrum="fast", seed=42)
    _, sv_slow = generate_matrix(m=50, n=rank, spectrum="slow", seed=42)
    _, sv_gap = generate_matrix(m=50, n=rank, spectrum="gap", seed=42)

    np.testing.assert_allclose(sv_fast, np.exp(-np.arange(rank) / 5.0))
    np.testing.assert_allclose(sv_slow, 1.0 / (np.arange(1, rank + 1) ** 0.5))

    expected_gap = np.ones(rank)
    expected_gap[10:] = 0.1
    np.testing.assert_allclose(sv_gap, expected_gap)


def test_generate_matrix_reproducibility():
    A1, sv1 = generate_matrix(m=30, n=20, spectrum="slow", seed=7)
    A2, sv2 = generate_matrix(m=30, n=20, spectrum="slow", seed=7)
    A3, _ = generate_matrix(m=30, n=20, spectrum="slow", seed=8)

    np.testing.assert_array_equal(A1, A2)
    np.testing.assert_array_equal(sv1, sv2)
    assert not np.allclose(A1, A3)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"m": 0, "n": 10},
        {"m": -5, "n": 10},
        {"m": 10, "n": 0},
        {"m": 10, "n": -3},
        {"m": 20, "n": 10, "spectrum": "unknown"},
    ],
)
def test_generate_matrix_invalid_inputs(kwargs):
    with pytest.raises(ValueError):
        generate_matrix(**kwargs)
