import numpy as np
import time


def exact_svd(A, k):
    """
    Compute the exact truncated SVD of matrix A.

    Parameters
    ----------
    A : ndarray
        Input matrix.
    k : int
        Target rank.

    Returns
    -------
    A_approx : ndarray
        Rank-k approximation.
    U_k : ndarray
        First k left singular vectors.
    S_k : ndarray
        First k singular values.
    Vt_k : ndarray
        First k right singular vectors.
    relative_error : float
        Relative Frobenius error.
    elapsed_time : float
        Computation time in seconds.
    """
    m, n = A.shape

    if not 1 <= k <= min(m, n):
        raise ValueError("k must be between 1 and min(m, n).")

    start = time.perf_counter()

    U, S, Vt = np.linalg.svd(A, full_matrices=False)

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
