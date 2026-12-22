import numpy as np
import time


def randomized_svd(A, k, oversampling=5, n_iter=0, seed=42):
    """
    Compute randomized truncated SVD.

    Parameters
    ----------
    A : ndarray
        Input matrix (m x n).
    k : int
        Target rank.
    oversampling : int
        Number of additional random samples.
    n_iter : int
        Number of power iterations.
    seed : int
        Random seed.

    Returns
    -------
    A_approx : ndarray
        Rank-k approximation.
    U_k : ndarray
        Approximate left singular vectors.
    S_k : ndarray
        Approximate singular values.
    Vt_k : ndarray
        Approximate right singular vectors.
    relative_error : float
        Relative Frobenius error.
    elapsed_time : float
        Computation time.
    """
    m, n = A.shape

    if not 1 <= k <= min(m, n):
        raise ValueError("k must be between 1 and min(m, n).")

    if oversampling < 0:
        raise ValueError("oversampling must be non-negative.")

    if n_iter < 0:
        raise ValueError("n_iter must be non-negative.")

    start = time.perf_counter()

    l = min(k + oversampling, min(m, n))

    rng = np.random.default_rng(seed)
    Omega = rng.standard_normal((n, l))

    # Randomized range finder.
    Y = A @ Omega
    Q, _ = np.linalg.qr(Y, mode="reduced")

    # Power iteration with re-orthogonalization.
    for _ in range(n_iter):
        Z = A.T @ Q
        Z, _ = np.linalg.qr(Z, mode="reduced")

        Y = A @ Z
        Q, _ = np.linalg.qr(Y, mode="reduced")

    # Project A onto the low-dimensional subspace.
    B = Q.T @ A

    # SVD of the smaller matrix.
    Ub, S, Vt = np.linalg.svd(B, full_matrices=False)

    U = Q @ Ub

    U_k = U[:, :k]
    S_k = S[:k]
    Vt_k = Vt[:k, :]

    A_approx = (U_k * S_k) @ Vt_k

    elapsed_time = time.perf_counter() - start

    relative_error = (
        np.linalg.norm(A - A_approx, ord="fro")
        / np.linalg.norm(A, ord="fro")
    )

    return (
        A_approx,
        U_k,
        S_k,
        Vt_k,
        relative_error,
        elapsed_time
    )
