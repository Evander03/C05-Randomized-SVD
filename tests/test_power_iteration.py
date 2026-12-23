import numpy as np
import pytest

from src.matrix_generator import generate_matrix
from src.power_iteration import power_iteration


@pytest.mark.parametrize("m,n,l", [(60, 30, 15), (30, 60, 15), (20, 20, 20)])
@pytest.mark.parametrize("n_iter", [0, 1, 2])
def test_power_iteration_shape_and_orthonormality(m, n, l, n_iter):
    A, _ = generate_matrix(m=m, n=n, spectrum="fast", seed=42)
    Q = power_iteration(A, l=l, n_iter=n_iter, seed=99)

    assert Q.shape == (m, l)
    np.testing.assert_allclose(Q.T @ Q, np.eye(l), atol=1e-12)


def test_power_iteration_reproducibility():
    A, _ = generate_matrix(m=50, n=30, spectrum="gap", seed=42)
    Q1 = power_iteration(A, l=15, n_iter=2, seed=7)
    Q2 = power_iteration(A, l=15, n_iter=2, seed=7)
    np.testing.assert_array_equal(Q1, Q2)


@pytest.mark.parametrize("spectrum", ["fast", "gap"])
def test_power_iteration_improves_subspace_capture_on_nonflat_spectra(spectrum):
    A, _ = generate_matrix(m=120, n=60, spectrum=spectrum, seed=42)
    Q0 = power_iteration(A, l=15, n_iter=0, seed=101)
    Q2 = power_iteration(A, l=15, n_iter=2, seed=101)

    err0 = np.linalg.norm(A - Q0 @ (Q0.T @ A), ord="fro")
    err2 = np.linalg.norm(A - Q2 @ (Q2.T @ A), ord="fro")

    assert err2 < err0


def test_power_iteration_full_rank_capture():
    A, _ = generate_matrix(m=30, n=20, spectrum="slow", seed=42)
    Q = power_iteration(A, l=20, n_iter=0, seed=7)
    proj_err = np.linalg.norm(A - Q @ (Q.T @ A), ord="fro") / np.linalg.norm(A, ord="fro")
    assert proj_err < 1e-12


@pytest.mark.parametrize(
    "l,n_iter",
    [
        (0, 1),
        (-3, 1),
        (21, 1),
        (10, -1),
    ],
)
def test_power_iteration_invalid_inputs(l, n_iter):
    A, _ = generate_matrix(m=30, n=20, spectrum="fast", seed=42)
    with pytest.raises(ValueError):
        power_iteration(A, l=l, n_iter=n_iter, seed=42)
