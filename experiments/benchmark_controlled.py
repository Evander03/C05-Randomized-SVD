"""
Controlled Single-Thread BLAS Timing Benchmark (Member B).

Measures wall-clock runtime of Exact Truncated SVD vs. Randomized SVD across
q in {0, 1, 2, 3, 5} on the three primary matrix shapes (fast spectrum) under:
- Single-threaded BLAS (via threadpoolctl)
- Explicit per-configuration warmups
- Randomized execution order per formal round

Saves raw per-round records, summary statistics (median, Q25, Q75, mean), and
environment metadata under results/controlled/ without touching results/data/.
"""

import argparse
import json
import os
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
import threadpoolctl

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.experiment_config import (
    K,
    MATRIX_SHAPES,
    OVERSAMPLING,
    POWER_ITERATIONS,
    RANDOM_SEED,
)
from src.exact_svd import exact_svd
from src.matrix_generator import generate_matrix
from src.randomized_svd import randomized_svd


def run_controlled_benchmark(
    spectrum: str = "fast",
    warmups: int = 2,
    rounds: int = 10,
    blas_threads: int = 1,
    order_seed: int = 20261222,
):
    """Run controlled timing benchmark and return raw and summary DataFrames."""
    configs = [("Exact SVD", None)] + [
        ("Randomized SVD", q) for q in POWER_ITERATIONS
    ]
    rng_order = np.random.default_rng(order_seed)
    raw_rows = []

    with threadpoolctl.threadpool_limits(limits=blas_threads):
        active_blas = [
            {
                "internal_api": b.get("internal_api"),
                "user_api": b.get("user_api"),
                "num_threads": b.get("num_threads"),
                "version": b.get("version"),
            }
            for b in threadpoolctl.threadpool_info()
        ]

        for m, n in MATRIX_SHAPES:
            A, _ = generate_matrix(m=m, n=n, spectrum=spectrum, seed=RANDOM_SEED)
            shape_str = f"{m}x{n}"

            # Per-configuration warmup
            for alg, q in configs:
                for _ in range(warmups):
                    if alg == "Exact SVD":
                        exact_svd(A, K)
                    else:
                        randomized_svd(
                            A,
                            k=K,
                            oversampling=OVERSAMPLING,
                            n_iter=q,
                            seed=RANDOM_SEED,
                        )

            # Formal rounds with shuffled configuration order
            for r in range(1, rounds + 1):
                order = list(range(len(configs)))
                rng_order.shuffle(order)
                for pos, idx in enumerate(order, start=1):
                    alg, q = configs[idx]
                    if alg == "Exact SVD":
                        _, _, _, _, _, elapsed = exact_svd(A, K)
                    else:
                        _, _, _, _, _, elapsed = randomized_svd(
                            A,
                            k=K,
                            oversampling=OVERSAMPLING,
                            n_iter=q,
                            seed=RANDOM_SEED,
                        )
                    raw_rows.append(
                        {
                            "matrix_shape": shape_str,
                            "spectrum": spectrum,
                            "algorithm": alg,
                            "n_iter": -1 if q is None else int(q),
                            "round": r,
                            "execution_order": pos,
                            "matrix_seed": RANDOM_SEED,
                            "projection_seed": RANDOM_SEED,
                            "blas_threads": blas_threads,
                            "time_seconds": float(elapsed),
                            "time_ms": float(elapsed * 1000.0),
                        }
                    )

    df_raw = pd.DataFrame(raw_rows)

    summary_rows = []
    for m, n in MATRIX_SHAPES:
        shape_str = f"{m}x{n}"
        sub_shape = df_raw[df_raw["matrix_shape"] == shape_str]
        exact_med = float(
            sub_shape[sub_shape["algorithm"] == "Exact SVD"]["time_ms"].median()
        )
        for alg, q in configs:
            q_val = -1 if q is None else int(q)
            s = sub_shape[
                (sub_shape["algorithm"] == alg) & (sub_shape["n_iter"] == q_val)
            ]["time_ms"]
            med = float(s.median())
            summary_rows.append(
                {
                    "matrix_shape": shape_str,
                    "spectrum": spectrum,
                    "algorithm": alg,
                    "n_iter": q_val,
                    "rounds": int(len(s)),
                    "median_ms": med,
                    "q25_ms": float(s.quantile(0.25)),
                    "q75_ms": float(s.quantile(0.75)),
                    "mean_ms": float(s.mean()),
                    "min_ms": float(s.min()),
                    "max_ms": float(s.max()),
                    "speedup_vs_exact_median": float(exact_med / med),
                }
            )

    df_summary = pd.DataFrame(summary_rows)
    env_meta = {
        "os": f"{platform.system()} {platform.release()} ({platform.version()})",
        "cpu": platform.processor(),
        "logical_processors": os.cpu_count(),
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "pandas": pd.__version__,
        "blas_threads_requested": blas_threads,
        "blas_active": active_blas,
        "spectrum": spectrum,
        "warmups": warmups,
        "rounds": rounds,
        "order_seed": order_seed,
        "k": K,
        "oversampling": OVERSAMPLING,
        "ell": K + OVERSAMPLING,
    }
    return df_raw, df_summary, env_meta


def main():
    parser = argparse.ArgumentParser(
        description="Run controlled single-thread BLAS timing benchmark."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "results" / "controlled",
        help="Output directory for raw/summary CSV and environment metadata.",
    )
    parser.add_argument("--warmups", type=int, default=2)
    parser.add_argument("--rounds", type=int, default=10)
    parser.add_argument("--threads", type=int, default=1)
    args = parser.parse_args()

    out_dir = args.output_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    df_raw, df_summary, env_meta = run_controlled_benchmark(
        warmups=args.warmups, rounds=args.rounds, blas_threads=args.threads
    )

    df_raw.to_csv(out_dir / "timing_raw.csv", index=False)
    df_summary.to_csv(out_dir / "timing_summary.csv", index=False)
    (out_dir / "environment.json").write_text(
        json.dumps(env_meta, indent=2), encoding="utf-8"
    )

    print(f"Saved controlled timing records ({len(df_raw)} rows) to {out_dir}")
    print(df_summary[["matrix_shape", "algorithm", "n_iter", "median_ms", "q25_ms", "q75_ms", "speedup_vs_exact_median"]].to_string(index=False))


if __name__ == "__main__":
    main()
