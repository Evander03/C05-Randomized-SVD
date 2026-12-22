import numpy as np


def generate_matrix(m=200, n=100, spectrum="fast", seed=42):
    """
    Generate a matrix with a controllable singular value spectrum.

    Parameters
    ----------
    m, n : int
        Matrix dimensions.
    spectrum : str
        "fast", "slow", or "gap".
    seed : int
        Random seed.

    Returns
    -------
    A : ndarray
        Generated m x n matrix.
    singular_values : ndarray
        The singular values used to construct A.
    """
    if m <= 0 or n <= 0:
        raise ValueError("Matrix dimensions must be positive.")

    rng = np.random.default_rng(seed)
    rank = min(m, n)

    # Generate orthonormal left and right singular vectors.
    U, _ = np.linalg.qr(rng.standard_normal((m, rank)))
    V, _ = np.linalg.qr(rng.standard_normal((n, rank)))

    # Construct different singular value spectra.
    if spectrum == "fast":
        singular_values = np.exp(
            -np.linspace(0, 5, rank)
        )

    elif spectrum == "slow":
        singular_values = 1.0 / (
            np.arange(1, rank + 1) ** 0.5
        )

    elif spectrum == "gap":
        singular_values = np.ones(rank)
        singular_values[10:] = 0.1

    else:
        raise ValueError(
            "spectrum must be 'fast', 'slow', or 'gap'."
        )

    A = U @ np.diag(singular_values) @ V.T

    return A, singular_values
