import numpy as np


def power_iteration(A, l, n_iter=2, seed=42):
    """
    Approximate the dominant left singular subspace of A.

    Parameters
    ----------
    A : ndarray
        Input matrix (m x n).
    l : int
        Number of basis vectors to compute.
    n_iter : int
        Number of power iterations.
    seed : int
        Random seed.

    Returns
    -------
    Q : ndarray
        Orthonormal basis for the approximate range of A.
    """
    m, n = A.shape

    if not 1 <= l <= min(m, n):
        raise ValueError("l must be between 1 and min(m, n).")

    if n_iter < 0:
        raise ValueError("n_iter must be non-negative.")

    rng = np.random.default_rng(seed)
    Omega = rng.standard_normal((n, l))

    # Initial random sampling.
    Y = A @ Omega
    Q, _ = np.linalg.qr(Y, mode="reduced")

    # Power iteration with re-orthogonalization.
    for _ in range(n_iter):
        Z = A.T @ Q
        Z, _ = np.linalg.qr(Z, mode="reduced")

        Y = A @ Z
        Q, _ = np.linalg.qr(Y, mode="reduced")

    return Q
