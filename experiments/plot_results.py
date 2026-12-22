
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "results" / "data" / "experiment_results.csv"
FIGURE_DIR = ROOT / "results" / "figures"

FIGURE_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_FILE)

# 汇总重复实验的平均值
summary = (
    df.groupby(
        ["spectrum", "matrix_shape", "algorithm", "n_iter"],
        as_index=False
    )[["relative_error", "time_seconds"]]
    .mean()
)

# 图 1：相对误差对比
fig, axes = plt.subplots(1, 3, figsize=(16, 5))

for ax, spectrum in zip(axes, ["fast", "slow", "gap"]):
    data = summary[summary["spectrum"] == spectrum]

    for shape in data["matrix_shape"].unique():
        subset = data[
            (data["matrix_shape"] == shape)
            & (data["algorithm"] == "Randomized SVD")
        ].sort_values("n_iter")

        ax.plot(
            subset["n_iter"],
            subset["relative_error"],
            marker="o",
            label=f"Randomized SVD {shape}"
        )

        exact = data[
            (data["matrix_shape"] == shape)
            & (data["algorithm"] == "Exact SVD")
        ]

        if not exact.empty:
            ax.axhline(
                exact["relative_error"].iloc[0],
                linestyle="--",
                alpha=0.6,
                label=f"Exact SVD {shape}"
            )

    ax.set_title(f"{spectrum.capitalize()} spectrum")
    ax.set_xlabel("Power iterations (q)")
    ax.set_ylabel("Relative Frobenius error")
    ax.set_xticks([0, 1, 2, 3, 5])
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=7)

fig.tight_layout()
fig.savefig(FIGURE_DIR / "relative_error.png", dpi=300)
plt.close(fig)

# 图 2：运行时间对比
fig, axes = plt.subplots(1, 3, figsize=(16, 5))

for ax, spectrum in zip(axes, ["fast", "slow", "gap"]):
    data = summary[summary["spectrum"] == spectrum]

    for shape in data["matrix_shape"].unique():
        subset = data[
            (data["matrix_shape"] == shape)
            & (data["algorithm"] == "Randomized SVD")
        ].sort_values("n_iter")

        ax.plot(
            subset["n_iter"],
            subset["time_seconds"],
            marker="o",
            label=f"Randomized SVD {shape}"
        )

        exact = data[
            (data["matrix_shape"] == shape)
            & (data["algorithm"] == "Exact SVD")
        ]

        if not exact.empty:
            ax.axhline(
                exact["time_seconds"].iloc[0],
                linestyle="--",
                alpha=0.6,
                label=f"Exact SVD {shape}"
            )

    ax.set_title(f"{spectrum.capitalize()} spectrum")
    ax.set_xlabel("Power iterations (q)")
    ax.set_ylabel("Time (seconds)")
    ax.set_xticks([0, 1, 2, 3, 5])
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=7)

fig.tight_layout()
fig.savefig(FIGURE_DIR / "running_time.png", dpi=300)
plt.close(fig)

print("Figures saved successfully:")
print(FIGURE_DIR / "relative_error.png")
print(FIGURE_DIR / "running_time.png")
