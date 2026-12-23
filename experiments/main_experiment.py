
"""
Course fixed main experiment for C05 Randomized SVD.

Dataset:
    data.npz, key="X", shape=(180, 240)

Fixed parameters:
    k = 10
    oversampling = 5
    ell = 15
    q = [0, 1, 2, 3]
    seeds = [17, 29, 43]

Outputs:
    output/results.csv
    output/summary.csv
    output/detail.csv
    output/compare.png
    output/protocol.json
"""

import sys
import json
import time
import hashlib
import platform
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# ============================================================
# 1. Project paths and imports
# ============================================================

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.randomized_svd import randomized_svd


DATA_PATH = ROOT / "data.npz"
OUTPUT_DIR = ROOT / "output"


# ============================================================
# 2. Fixed course experiment parameters
# ============================================================

K = 10
OVERSAMPLING = 5
ELL = K + OVERSAMPLING

POWER_ITERATIONS = [0, 1, 2, 3]
RANDOM_SEEDS = [17, 29, 43]

EXPECTED_SHAPE = (180, 240)


# ============================================================
# 3. Load and validate the teacher-provided matrix
# ============================================================

def load_matrix():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    with np.load(DATA_PATH) as data:
        if "X" not in data:
            raise KeyError(
                "The data.npz file does not contain key 'X'."
            )
        A = data["X"]

    if A.shape != EXPECTED_SHAPE:
        raise ValueError(
            f"Expected matrix shape {EXPECTED_SHAPE}, "
            f"but got {A.shape}."
        )

    if not np.isfinite(A).all():
        raise ValueError(
            "The matrix contains NaN or Inf values."
        )

    if K + OVERSAMPLING > min(A.shape):
        raise ValueError(
            "Sampling dimension exceeds matrix dimensions."
        )

    return A


# ============================================================
# 4. Compute the exact rank-k truncated SVD baseline
# ============================================================

def exact_truncated_svd(A, k):
    start = time.perf_counter()

    U, S, Vt = np.linalg.svd(
        A,
        full_matrices=False
    )

    U_k = U[:, :k]
    S_k = S[:k]
    Vt_k = Vt[:k, :]

    A_approx = (U_k * S_k) @ Vt_k

    relative_error = (
        np.linalg.norm(A - A_approx, ord="fro")
        / np.linalg.norm(A, ord="fro")
    )

    elapsed_time = time.perf_counter() - start

    return relative_error, elapsed_time


# ============================================================
# 5. Run the 12 randomized SVD experiments
# ============================================================

def run_experiments(A):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    optimal_error, exact_time = exact_truncated_svd(A, K)

    records = []

    total_runs = len(POWER_ITERATIONS) * len(RANDOM_SEEDS)
    current_run = 0

    for q in POWER_ITERATIONS:
        for seed in RANDOM_SEEDS:
            current_run += 1

            (
                A_approx,
                U_k,
                S_k,
                Vt_k,
                relative_error,
                elapsed_time
            ) = randomized_svd(
                A,
                k=K,
                oversampling=OVERSAMPLING,
                n_iter=q,
                seed=seed
            )

            error_ratio = relative_error / optimal_error

            # Orthogonality error of the returned left singular vectors.
            orthogonality_error = np.linalg.norm(
                U_k.T @ U_k - np.eye(K),
                ord="fro"
            )

            # Initial projection: 1 multiplication.
            # Each power iteration: 2 multiplications.
            # Final compression Q.T @ A: 1 multiplication.
            main_matrix_multiplications = 2 * q + 2

            record = {
                "algorithm": "Randomized SVD",
                "matrix_shape": f"{A.shape[0]}x{A.shape[1]}",
                "k": K,
                "oversampling": OVERSAMPLING,
                "ell": ELL,
                "n_iter": q,
                "random_seed": seed,
                "relative_error": relative_error,
                "optimal_error": optimal_error,
                "error_ratio": error_ratio,
                "orthogonality_error": orthogonality_error,
                "main_matrix_multiplications":
                    main_matrix_multiplications,
                "time_seconds": elapsed_time,
                "exact_time_seconds": exact_time
            }

            records.append(record)

            print(
                f"[{current_run}/{total_runs}] "
                f"q={q}, seed={seed}, "
                f"error_ratio={error_ratio:.8f}, "
                f"time={elapsed_time:.6f}s"
            )

    return pd.DataFrame(records), exact_time


# ============================================================
# 6. Save detailed results and summary
# ============================================================

def save_results(df):
    results_path = OUTPUT_DIR / "results.csv"
    summary_path = OUTPUT_DIR / "summary.csv"
    detail_path = OUTPUT_DIR / "detail.csv"

    # All 12 individual experimental records.
    df.to_csv(
        results_path,
        index=False,
        encoding="utf-8-sig"
    )

    # Summary statistics for each power iteration setting.
    summary = (
        df.groupby("n_iter")
        .agg(
            sample_size=("error_ratio", "count"),
            mean_error_ratio=("error_ratio", "mean"),
            std_error_ratio=("error_ratio", "std"),
            mean_relative_error=("relative_error", "mean"),
            mean_orthogonality_error=(
                "orthogonality_error", "mean"
            ),
            mean_time_seconds=("time_seconds", "mean"),
            std_time_seconds=("time_seconds", "std")
        )
        .reset_index()
    )

    summary.to_csv(
        summary_path,
        index=False,
        encoding="utf-8-sig"
    )

    # Detailed indicators required for analysis.
    detail_columns = [
        "n_iter",
        "random_seed",
        "relative_error",
        "optimal_error",
        "error_ratio",
        "orthogonality_error",
        "main_matrix_multiplications",
        "time_seconds"
    ]

    df[detail_columns].to_csv(
        detail_path,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nSaved:")
    print(results_path)
    print(summary_path)
    print(detail_path)


# ============================================================
# 7. Plot comparison figure
# ============================================================

def plot_comparison(df):
    plt.figure(figsize=(9, 6))

    for seed in RANDOM_SEEDS:
        subset = df[df["random_seed"] == seed]

        plt.plot(
            subset["n_iter"],
            subset["error_ratio"],
            marker="o",
            label=f"Seed {seed}"
        )

    plt.axhline(
        y=1.0,
        linestyle="--",
        label="Optimal truncated SVD"
    )

    plt.xticks(POWER_ITERATIONS)
    plt.xlabel("Number of power iterations (q)")
    plt.ylabel("Error ratio")
    plt.title(
        "Randomized SVD vs. Optimal Truncated SVD"
    )

    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()

    figure_path = OUTPUT_DIR / "compare.png"
    plt.savefig(figure_path, dpi=300)
    plt.close()

    print(f"Saved: {figure_path}")


# ============================================================
# 8. Save experiment protocol and environment information
# ============================================================

def save_protocol(A):
    data_hash = hashlib.sha256(
        DATA_PATH.read_bytes()
    ).hexdigest()

    protocol = {
        "experiment_type": "Course fixed main experiment",
        "dataset": {
            "file": "data.npz",
            "key": "X",
            "shape": list(A.shape),
            "dtype": str(A.dtype),
            "sha256": data_hash
        },
        "matrix_design": {
            "generation_seed": 1701,
            "singular_value_decay": "j^(-0.65)",
            "note": (
                "Metadata from the teacher-provided "
                "dataset specification."
            )
        },
        "parameters": {
            "target_rank_k": K,
            "oversampling": OVERSAMPLING,
            "sampling_dimension_ell": ELL,
            "power_iterations": POWER_ITERATIONS,
            "random_seeds": RANDOM_SEEDS
        },
        "experiment_count": (
            len(POWER_ITERATIONS) * len(RANDOM_SEEDS)
        ),
        "implementation": {
            "power_iteration_order": [
                "A.T @ Q",
                "QR",
                "A @ Z",
                "QR"
            ],
            "explicit_AA_transpose": False,
            "main_matrix_multiplications": {
                str(q): 2 * q + 2
                for q in POWER_ITERATIONS
            }
        },
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "platform": platform.platform()
        }
    }

    protocol_path = OUTPUT_DIR / "protocol.json"

    with open(protocol_path, "w", encoding="utf-8") as f:
        json.dump(
            protocol,
            f,
            ensure_ascii=False,
            indent=4
        )

    print(f"Saved: {protocol_path}")


# ============================================================
# 9. Main entry point
# ============================================================

def main():
    print("=" * 60)
    print("C05 Course Fixed Main Experiment")
    print("=" * 60)

    print("\nLoading teacher-provided matrix...")
    A = load_matrix()

    print(f"Matrix shape: {A.shape}")
    print(f"Matrix dtype: {A.dtype}")
    print(f"Target rank: {K}")
    print(f"Oversampling: {OVERSAMPLING}")
    print(f"Sampling dimension: {ELL}")

    print("\nRunning randomized SVD experiments...")
    df, exact_time = run_experiments(A)

    save_results(df)
    plot_comparison(df)
    save_protocol(A)

    print("\n" + "=" * 60)
    print("Main experiment completed.")
    print(f"Randomized SVD runs: {len(df)}")
    print(f"Exact SVD baseline time: {exact_time:.6f}s")
    print(f"Output directory: {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
