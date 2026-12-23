"""
Independent Subspace Recovery & Spectral-Norm Analysis (Member B).

Computes principal angles between the exact leading rank-k singular subspace
and the Randomized SVD rank-k subspace across all 135 primary randomized
configurations without modifying any original data or figures.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.linalg import subspace_angles

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.experiment_config import (
    K,
    MATRIX_SHAPES,
    NUM_REPEATS,
    OVERSAMPLING,
    POWER_ITERATIONS,
    RANDOM_SEED,
    SPECTRUM_TYPES,
)
from src.exact_svd import exact_svd
from src.matrix_generator import generate_matrix
from src.randomized_svd import randomized_svd


def compute_subspace_metrics():
    """Evaluate Frobenius ratio, principal angles, and spectral error ratio."""
    rows = []

    for spectrum in SPECTRUM_TYPES:
        for m, n in MATRIX_SHAPES:
            A, singular_values = generate_matrix(
                m=m, n=n, spectrum=spectrum, seed=RANDOM_SEED
            )
            optimal_fro = np.sqrt(np.sum(singular_values[K:] ** 2)) / np.linalg.norm(
                singular_values
            )
            optimal_spec = float(singular_values[K])  # sigma_{k+1}

            _, U_exact, _, Vt_exact, _, _ = exact_svd(A, K)
            V_exact = Vt_exact.T

            for q in POWER_ITERATIONS:
                for repeat in range(NUM_REPEATS):
                    seed = RANDOM_SEED + repeat
                    A_approx, U_rand, _, Vt_rand, rel_err, _ = randomized_svd(
                        A,
                        k=K,
                        oversampling=OVERSAMPLING,
                        n_iter=q,
                        seed=seed,
                    )
                    V_rand = Vt_rand.T

                    left_angles = subspace_angles(U_exact, U_rand)
                    right_angles = subspace_angles(V_exact, V_rand)
                    left_max_rad = float(np.max(left_angles))
                    right_max_rad = float(np.max(right_angles))

                    spec_err = float(np.linalg.norm(A - A_approx, ord=2))

                    rows.append(
                        {
                            "spectrum": spectrum,
                            "matrix_shape": f"{m}x{n}",
                            "n_iter": q,
                            "repeat": repeat + 1,
                            "seed": seed,
                            "relative_error": float(rel_err),
                            "optimal_error": float(optimal_fro),
                            "error_ratio": float(rel_err / optimal_fro),
                            "excess_fro_pct": float((rel_err / optimal_fro - 1.0) * 100.0),
                            "spectral_error_ratio": float(spec_err / optimal_spec),
                            "left_max_angle_deg": float(np.degrees(left_max_rad)),
                            "right_max_angle_deg": float(np.degrees(right_max_rad)),
                            "sin_left_max_angle": float(np.sin(left_max_rad)),
                        }
                    )

    return pd.DataFrame(rows)


def plot_subspace_comparison(df: pd.DataFrame, output_path: Path):
    """Plot excess Frobenius error vs. maximum left subspace principal angle."""
    shapes = ["200x100", "500x300", "1000x800"]
    colors = {"200x100": "#1f77b4", "500x300": "#ff7f0e", "1000x800": "#2ca02c"}
    titles = {
        "fast": r"Fast Decay ($\sigma_{11}/\sigma_{10} = 0.819$)",
        "slow": r"Slow Decay ($\sigma_{11}/\sigma_{10} = 0.953$)",
        "gap": r"Clear Gap ($\sigma_{11}/\sigma_{10} = 0.100$)",
    }

    summary = (
        df.groupby(["spectrum", "matrix_shape", "n_iter"], as_index=False)[
            ["error_ratio", "left_max_angle_deg", "spectral_error_ratio"]
        ]
        .agg(["mean", "max"])
    )
    summary.columns = [
        "_".join(col).rstrip("_") for col in summary.columns.to_flat_index()
    ]

    fig, axes = plt.subplots(2, 3, figsize=(15.5, 8.2), sharex=True)

    for col_idx, spectrum in enumerate(["fast", "slow", "gap"]):
        ax_top = axes[0, col_idx]
        ax_bot = axes[1, col_idx]
        sub = summary[summary["spectrum"] == spectrum]

        for shape in shapes:
            s = sub[sub["matrix_shape"] == shape].sort_values("n_iter")
            # Floor tiny float rounding <= 0 for log-scale display only
            excess = np.maximum(s["error_ratio_mean"].to_numpy() - 1.0, 1e-12)

            ax_top.plot(
                s["n_iter"],
                excess,
                marker="o",
                linewidth=1.8,
                color=colors[shape],
                label=shape,
            )
            ax_bot.plot(
                s["n_iter"],
                s["left_max_angle_deg_mean"],
                marker="s",
                linewidth=1.8,
                color=colors[shape],
                label=f"{shape} (mean)",
            )

        # Reference 1% excess Frobenius line
        ax_top.axhline(0.01, linestyle="--", color="#666666", alpha=0.75, label="1% excess ($R_F=1.01$)")
        ax_top.set_yscale("log")
        ax_top.set_ylim(5e-13, 1.5)
        ax_top.set_title(titles[spectrum], fontsize=11, fontweight="bold")
        ax_top.grid(True, which="both", alpha=0.25)
        if col_idx == 0:
            ax_top.set_ylabel("Excess Frobenius Ratio $(R_F - 1)$\n(log scale, floor $10^{-12}$)")
        if col_idx == 2:
            ax_top.legend(fontsize=8, loc="upper right")

        ax_bot.set_ylim(-3, 95)
        ax_bot.set_yticks([0, 15, 30, 45, 60, 75, 90])
        ax_bot.set_xticks([0, 1, 2, 3, 5])
        ax_bot.set_xlabel("Power Iterations ($q$)")
        ax_bot.grid(True, alpha=0.25)
        if col_idx == 0:
            ax_bot.set_ylabel(r"Max Left Principal Angle $\theta_{\max}$ (deg)")
        if col_idx == 2:
            ax_bot.legend(fontsize=8, loc="upper right")

    # Data-driven highlight of the reference slow-decay counterexample (200x100, q=2, run 1)
    case_df = df.loc[
        (df["spectrum"] == "slow")
        & (df["matrix_shape"] == "200x100")
        & (df["n_iter"] == 2)
        & (df["repeat"] == 1)
    ]
    if len(case_df) != 1:
        raise ValueError(f"Expected 1 reference slow-decay case, found {len(case_df)}.")
    case = case_df.iloc[0]
    case_q = int(case["n_iter"])
    case_theta = float(case["left_max_angle_deg"])
    case_rf = float(case["error_ratio"])
    case_excess = float(case["excess_fro_pct"])

    axes[1, 1].scatter(
        [case_q],
        [case_theta],
        marker="*",
        s=150,
        color="#d97706",
        edgecolors="#78350f",
        linewidths=0.8,
        zorder=6,
        label="Individual run (200x100, q=2, run 1)",
    )
    axes[1, 1].annotate(
        f"200x100, q={case_q} (run 1):\n"
        f"$R_F={case_rf:.4f}$ (+{case_excess:.2f}%)\n"
        f"yet $\\theta_{{\\max}}={case_theta:.1f}^\\circ$",
        xy=(case_q + 0.06, case_theta - 0.4),
        xytext=(2.65, 65),
        fontsize=8.5,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#fff4e5", edgecolor="#d97706"),
        arrowprops=dict(arrowstyle="->", color="#d97706", lw=1.2),
    )

    fig.suptitle(
        "Frobenius Reconstruction Optimality vs. Leading Rank-10 Subspace Recovery (Mean over 3 Repeats)",
        fontsize=12.5,
        fontweight="bold",
        y=0.98,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=300)
    plt.close(fig)


def main():
    out_dir = ROOT / "results" / "extended"
    out_dir.mkdir(parents=True, exist_ok=True)

    df = compute_subspace_metrics()
    csv_path = out_dir / "subspace_angles.csv"
    fig_path = out_dir / "subspace_vs_frobenius.png"

    df.to_csv(csv_path, index=False)
    plot_subspace_comparison(df, fig_path)

    print(f"Saved {len(df)} records to: {csv_path}")
    print(f"Saved figure to: {fig_path}\n")

    summary = (
        df.groupby(["spectrum", "n_iter"])
        .agg(
            rf_mean=("error_ratio", "mean"),
            rf_max=("error_ratio", "max"),
            r2_mean=("spectral_error_ratio", "mean"),
            r2_max=("spectral_error_ratio", "max"),
            ang_u_mean=("left_max_angle_deg", "mean"),
            ang_u_max=("left_max_angle_deg", "max"),
            ang_v_mean=("right_max_angle_deg", "mean"),
            ang_v_max=("right_max_angle_deg", "max"),
        )
        .reset_index()
    )
    print("=== SUMMARY BY SPECTRUM & Q ===")
    print(summary.to_string(index=False))

    print("\n=== SLOW 200x100 SEED=42 (REPEAT 1) TRAJECTORY ===")
    case = df[
        (df["spectrum"] == "slow")
        & (df["matrix_shape"] == "200x100")
        & (df["repeat"] == 1)
    ][
        [
            "n_iter",
            "error_ratio",
            "spectral_error_ratio",
            "left_max_angle_deg",
            "right_max_angle_deg",
            "sin_left_max_angle",
        ]
    ]
    print(case.to_string(index=False))


if __name__ == "__main__":
    main()
