# Experimental Analysis

## 1. Experimental Objective

This experiment investigates how effectively Randomized Singular Value Decomposition (Randomized SVD) approximates the top 10 singular components of a matrix using 15 random directions ($k = 10$, oversampling $p = 5$, sampling dimension $l = k + p = 15$).

We compare dense Exact Truncated SVD (`np.linalg.svd(..., full_matrices=False)` followed by rank-$k$ truncation) with Randomized SVD under different power iteration counts. The main objectives are:

- Evaluate the rank-10 approximation accuracy of Randomized SVD relative to the Eckart–Young–Mirsky optimum.
- Investigate how different singular value distributions affect both theoretical compressibility and randomized convergence.
- Analyze how power iterations improve approximation accuracy and trade off against computational cost.
- Compare the execution time of Randomized SVD against the dense Exact Truncated SVD baseline.

## 2. Experimental Settings

The experiments use three types of synthetic matrices $A = U \Sigma V^T \in \mathbb{R}^{m \times n}$ with $r = \min(m, n)$ and orthonormal-column factors $U \in \mathbb{R}^{m \times r}$, $V \in \mathbb{R}^{n \times r}$ ($U^T U = V^T V = I_r$):

- **Fast decay:** $\sigma_j = \exp(-(j-1)/5)$ for $j = 1, \dots, r$ (boundary ratio $\sigma_{11}/\sigma_{10} = e^{-1/5} \approx 0.8187$).
- **Slow decay:** $\sigma_j = 1 / \sqrt{j}$ for $j = 1, \dots, r$ (boundary ratio $\sigma_{11}/\sigma_{10} = \sqrt{10/11} \approx 0.9535$).
- **Clear spectral gap:** $\sigma_1 = \dots = \sigma_{10} = 1$, while $\sigma_{11} = \dots = \sigma_r = 0.1$ (boundary ratio $\sigma_{11}/\sigma_{10} = 0.1000$).

The main experimental parameters are:

| Parameter | Value |
|---|---|
| Target rank ($k$) | 10 |
| Oversampling parameter ($p$) | 5 |
| Sampling dimension ($l = k + p$) | 15 |
| Power iteration counts ($q$) | 0, 1, 2, 3, 5 |
| Matrix sizes ($m \times n$) | $200\times 100$, $500\times 300$, $1000\times 800$ |
| Spectrum types | Fast decay, Slow decay, Clear spectral gap |
| Repeated runs per configuration | 3 (total 162 records: 27 Exact + 135 Randomized) |

Approximation accuracy is evaluated using the relative Frobenius error:

$$
E_{\mathrm{rel}} = \frac{\|A - \widehat{A}_{10}\|_F}{\|A\|_F}
$$

and the error ratio against the theoretical optimal rank-10 error $E_{\mathrm{opt}}$ (computed from the prescribed singular values $\sigma_1, \dots, \sigma_r$ and verified by Exact Truncated SVD):

$$
E_{\mathrm{opt}} = \frac{\sqrt{\sum_{j=11}^{r} \sigma_j^2}}{\sqrt{\sum_{j=1}^{r} \sigma_j^2}},
\qquad
R = \frac{E_{\mathrm{rel}}}{E_{\mathrm{opt}}}
$$

We also track the optimal rank-10 energy retention $\eta_{10} = 1 - E_{\mathrm{opt}}^2$ to separate intrinsic matrix compressibility from randomized approximation optimality. Runtime is measured via `time.perf_counter()` and includes the core decomposition and rank-10 reconstruction, excluding matrix generation and error evaluation.

## 3. Accuracy Analysis

### 3.1 Theoretical Compressibility vs. Approximation Optimality

Before comparing algorithms, Table 1 summarizes the theoretical rank-10 optimal relative Frobenius error and retained matrix energy across all nine test matrices.

| Spectrum | Matrix Size | Optimal Relative Error ($E_{\mathrm{opt}}$) | Retained Energy ($\eta_{10} = 1 - E_{\mathrm{opt}}^2$) |
| :--- | :--- | :---: | :---: |
| Fast decay | $200\times 100$ | 0.13534 | 98.17% |
| Fast decay | $500\times 300$ | 0.13534 | 98.17% |
| Fast decay | $1000\times 800$ | 0.13534 | 98.17% |
| Slow decay | $200\times 100$ | 0.65982 | 56.46% |
| Slow decay | $500\times 300$ | 0.73062 | 46.62% |
| Slow decay | $1000\times 800$ | 0.77246 | 40.33% |
| Clear gap | $200\times 100$ | 0.28735 | 91.74% |
| Clear gap | $500\times 300$ | 0.47414 | 77.52% |
| Clear gap | $1000\times 800$ | 0.66433 | 55.87% |

Even an optimal rank-10 approximation retains only 40.33% of total Frobenius energy on the $1000\times 800$ slowly decaying matrix. Thus, an error ratio $R \approx 1$ indicates **near-optimal rank-10 Frobenius approximation**, rather than small absolute reconstruction error in every regime.

### 3.2 Comparison of Different Spectrum Types

Exact Truncated SVD achieves $R = 1.000000$ across all 27 runs (up to $10^{-16}$ floating-point rounding). Table 2 summarizes all 135 Randomized SVD runs from `results/data/experiment_results.csv` (9 individual runs per `(spectrum, q)` group across the 3 matrix sizes and 3 repeats):

| Spectrum | $q$ | Error Ratio Min–Max (Individual Runs) | Error Ratio Mean $\pm$ Std | Runs with $R \le 1.01$ |
| :--- | :---: | :---: | :---: | :---: |
| Fast decay | 0 | 1.1248–1.5392 | $1.2387 \pm 0.1315$ | 0 / 9 |
| Fast decay | 1 | 1.0001–1.0065 | $1.0012 \pm 0.0020$ | 9 / 9 |
| Fast decay | 2 | 1.0000–1.0001 | $1.0000 \pm 0.0000$ | 9 / 9 |
| Fast decay | 3 | 1.0000–1.0000 | $1.0000 \pm 0.0000$ | 9 / 9 |
| Fast decay | 5 | 1.0000–1.0000 | $1.0000 \pm 0.0000$ | 9 / 9 |
| Slow decay | 0 | 1.1359–1.2038 | $1.1649 \pm 0.0258$ | 0 / 9 |
| Slow decay | 1 | 1.0063–1.0233 | $1.0130 \pm 0.0054$ | 3 / 9 |
| Slow decay | 2 | 1.0011–1.0064 | $1.0027 \pm 0.0016$ | 9 / 9 |
| Slow decay | 3 | 1.0003–1.0034 | $1.0009 \pm 0.0010$ | 9 / 9 |
| Slow decay | 5 | 1.0000–1.0010 | $1.0002 \pm 0.0003$ | 9 / 9 |
| Clear gap | 0 | 1.2402–1.7009 | $1.4052 \pm 0.1609$ | 0 / 9 |
| Clear gap | 1 | 1.0001–1.0004 | $1.0001 \pm 0.0001$ | 9 / 9 |
| Clear gap | 2 | 1.0000–1.0000 | $1.0000 \pm 0.0000$ | 9 / 9 |
| Clear gap | 3 | 1.0000–1.0000 | $1.0000 \pm 0.0000$ | 9 / 9 |
| Clear gap | 5 | 1.0000–1.0000 | $1.0000 \pm 0.0000$ | 9 / 9 |

- **Fast-decaying spectrum:** Without power iteration ($q = 0$), the error ratio spans **1.12–1.54** across individual runs. After one power iteration ($q = 1$), it drops to **1.0001–1.0065**, and by $q = 2$ the maximum observed excess Frobenius error ratio is approximately **$7.014\times 10^{-5}$** ($R_F - 1 < 7.1\times 10^{-5}$).
- **Slowly decaying spectrum:** With $q = 0$, the error ratio is **1.14–1.20** (`1.1359–1.2038`). After one iteration ($q = 1$), it drops to **1.006–1.023** (`1.0063–1.0233`), with only 3 of 9 runs below 1.01. By $q = 2$, all 9 runs fall within **1.001–1.006**, and further iterations ($q = 3, 5$) continue reducing the residual error toward 1.
- **Clear spectral gap:** At $q = 0$, the large flat tail ($\sigma_{11}=\dots=\sigma_r=0.1$) injects substantial tail energy into the random projection, producing error ratios of **1.24–1.70** (`1.2402–1.7009`). However, after just one power iteration ($q = 1$), the error ratio plummets to **1.00006–1.00037**, and by $q = 2$ it matches the theoretical optimum to six decimal places.

### 3.3 Effect of Power Iterations

Conceptually, $q$ power iterations act on the singular spectrum as $(AA^T)^q A \Omega = U \Sigma^{2q+1} V^T \Omega$, raising the relative suppression ratio at the rank boundary to $(\sigma_{11}/\sigma_{10})^{2q+1}$:

- For **clear gap**, $0.1^{2q+1}$ drops from $0.1$ ($q=0$) to $10^{-3}$ ($q=1$) and $10^{-5}$ ($q=2$), explaining immediate convergence.
- For **fast decay**, $0.8187^{2q+1}$ steadily suppresses the tail while higher-index singular values decay exponentially.
- For **slow decay**, $0.9535^{2q+1}$ decays much more gently ($0.867$ at $q=1$, $0.788$ at $q=2$), so additional iterations yield noticeable ongoing improvement.

Across all 27 randomized trials at each $q$ in the committed dataset, the descriptive count of runs within 1% of optimal Frobenius error ($R \le 1.01$) rises from **0/27** ($q=0$) to **21/27** ($q=1$) and **27/27** ($q \in \{2, 3, 5\}$).

![Relative Frobenius Error Comparison](../../results/figures/relative_error.png)

*Figure 1. Relative Frobenius error under different power iteration counts and spectrum types. Curves show the mean across three repeated trials per configuration, while dashed lines show the Exact Truncated SVD baseline; Table 2 reports individual-run min–max and mean $\pm$ std.*

## 4. Runtime Analysis

Randomized SVD reduces computational cost by projecting $A \in \mathbb{R}^{m\times n}$ onto an $l$-dimensional subspace ($l = 15$) before computing a small $l \times n$ SVD. Each power iteration adds two block matrix multiplications with $A$ and $A^T$ plus two reduced QR decompositions, giving $2q + 2$ block passes over $A$ (equivalent to $(2q+2)l$ matrix–vector products; e.g., $q=2, l=15$ performs 6 block passes / 90 MatVecs).

Table 3 summarizes the measured runtimes from `results/data/experiment_results.csv` in milliseconds (individual runs across all spectra and tested $q$):

| Matrix Size | Exact SVD Min–Max (ms) | Exact SVD Median / Mean $\pm$ Std (ms) | Randomized SVD Min–Max (ms) | Randomized SVD Median / Mean $\pm$ Std (ms) |
| :--- | :---: | :---: | :---: | :---: |
| $200\times 100$ | 16.012–43.799 | 19.742 / $22.063 \pm 8.496$ | 0.411–4.750 | 1.531 / $1.805 \pm 1.017$ |
| $500\times 300$ | 41.708–242.194 | 103.807 / $136.187 \pm 78.068$ | 1.843–26.408 | 6.262 / $8.630 \pm 6.611$ |
| $1000\times 800$ | 794.457–948.453 | 883.132 / $874.384 \pm 52.409$ | 7.643–107.700 | 33.248 / $37.439 \pm 22.290$ |

As matrix size increases, the runtime advantage of Randomized SVD over the dense Exact SVD baseline becomes increasingly pronounced. In the 3-repeat multi-threaded CSV, individual runtimes do not increase monotonically with every $q$. An archived single-threaded BLAS benchmark with warmup and randomized execution order (`experiments/benchmark_controlled.py`, `results/controlled/timing_summary.csv`) showed strictly monotonic, approximately linear median runtime scaling with $q$ across all three matrix sizes, consistent with scheduling, warmup, and threading variance in the original runs.

![Running Time Comparison](../../results/figures/running_time.png)

*Figure 2. Runtime comparison between dense Exact Truncated SVD and Randomized SVD under different configurations (mean across three repeated trials per configuration, linear vertical scale).*

## 5. Discussion and Limitations

Several key conclusions and limitations emerge from these experiments:

1. **Spectral structure governs both compressibility and convergence:** Fast-decaying and clear-gap spectra reach near-optimal Frobenius error after $q = 1\text{–}2$ power iterations, whereas slowly decaying spectra converge more gradually and inherently lose substantial energy under rank-10 truncation.
2. **Power iteration dramatically improves accuracy at moderate cost:** A small number of power iterations ($q = 1\text{–}2$) eliminates most of the excess Frobenius error of basic random projection while keeping runtime far below dense full SVD-then-truncate.
3. **Near-optimal Frobenius error does not guarantee subspace recovery:** Independent principal-angle evaluation across all 135 randomized runs (`results/extended/subspace_angles.csv`) shows that at $q = 2$, fast-decay matrices reach a maximum left principal angle of approximately `1.015 deg` ($< 1.02\,\mathrm{deg}$) and clear-gap matrices reach `0.018 deg`, whereas slow-decay matrices still span `15.60–82.40 deg` (mean `33.64 deg`, and `15.60–51.55 deg` even when excluding `repeat = 1` with shared `seed = 42`). In the worst individual run (`200×100`, run 1), $R_F = 1.0064$ (+0.64%) yet $\theta_{\max}^{(U)} = 82.40\,\mathrm{deg}$ ($R_2 = 1.0849$). Even at $q = 5$, max $\theta_{\max}^{(U)}$ remains `23.92 deg`.
4. **Methodological boundaries:** The baseline compares against dense economy SVD (`np.linalg.svd(..., full_matrices=False)`), not iterative partial SVD (`svds`); experiments use synthetic matrices up to $1000\times 800$ with 3 repeats (and shared initial seed `42` between matrix generation and the first randomized trial); and memory usage and hardware FLOP counts are left for future work.
