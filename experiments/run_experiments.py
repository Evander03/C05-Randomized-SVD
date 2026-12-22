
import sys
from pathlib import Path
import time

import numpy as np
import pandas as pd

# Make the repository root importable.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.matrix_generator import generate_matrix
from src.exact_svd import exact_svd
from src.randomized_svd import randomized_svd

from experiments.experiment_config import (
    K,
    OVERSAMPLING,
    POWER_ITERATIONS,
    SPECTRUM_TYPES,
    MATRIX_SHAPES,
    NUM_REPEATS,
    RANDOM_SEED,
)


def run_experiments():
    """Run all experiments and save results to CSV."""

    results = []

    total = (
        len(SPECTRUM_TYPES)
        * len(MATRIX_SHAPES)
    )

    case_number = 0

    for spectrum in SPECTRUM_TYPES:
        for m, n in MATRIX_SHAPES:
            case_number += 1

            print(
                f"\n[{case_number}/{total}] "
                f"Spectrum={spectrum}, Matrix={m}x{n}"
            )

            # Generate one fixed test matrix for this case.
            A, singular_values = generate_matrix(
                m=m,
                n=n,
                spectrum=spectrum,
                seed=RANDOM_SEED
            )

            # Theoretical optimal rank-k relative error.
            optimal_error = (
                np.sqrt(np.sum(singular_values[K:] ** 2))
                / np.linalg.norm(singular_values)
            )

            # Run exact SVD.
            for repeat in range(NUM_REPEATS):
                (
                    _,
                    _,
                    _,
                    _,
                    error,
                    elapsed
                ) = exact_svd(A, K)

                results.append({
                    "spectrum": spectrum,
                    "matrix_shape": f"{m}x{n}",
                    "algorithm": "Exact SVD",
                    "n_iter": 0,
                    "repeat": repeat + 1,
                    "relative_error": error,
                    "optimal_error": optimal_error,
                    "error_ratio": (
                        error / optimal_error
                        if optimal_error > 0 else np.nan
                    ),
                    "time_seconds": elapsed,
                })

            # Run randomized SVD with different power iterations.
            for q in POWER_ITERATIONS:
                for repeat in range(NUM_REPEATS):
                    (
                        _,
                        _,
                        _,
                        _,
                        error,
                        elapsed
                    ) = randomized_svd(
                        A,
                        k=K,
                        oversampling=OVERSAMPLING,
                        n_iter=q,
                        seed=RANDOM_SEED + repeat
                    )

                    results.append({
                        "spectrum": spectrum,
                        "matrix_shape": f"{m}x{n}",
                        "algorithm": "Randomized SVD",
                        "n_iter": q,
                        "repeat": repeat + 1,
                        "relative_error": error,
                        "optimal_error": optimal_error,
                        "error_ratio": (
                            error / optimal_error
                            if optimal_error > 0 else np.nan
                        ),
                        "time_seconds": elapsed,
                    })

                    print(
                        f"  q={q}, repeat={repeat + 1}, "
                        f"error={error:.6e}, "
                        f"time={elapsed:.4f}s"
                    )

    # Save all experimental results.
    output_dir = ROOT / "results" / "data"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "experiment_results.csv"

    df = pd.DataFrame(results)
    df.to_csv(output_file, index=False)

    print("\nAll experiments completed.")
    print(f"Results saved to: {output_file}")

    # Print a summary.
    summary = (
        df.groupby(["spectrum", "matrix_shape", "algorithm", "n_iter"])
        [["relative_error", "time_seconds"]]
        .mean()
        .reset_index()
    )

    print("\nExperiment summary:")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    run_experiments()
