# Can 15 Random Directions Approximate the Top 10 Singular Components?

## Randomized SVD and Power Iteration: An Experimental Study

**Course:** analysis and computation of high-dimensional data

**Project Type:** Final Research Project

**Authors:** Zhang Zelong, Wang Wenjie

**Date:** December 2026

---

## Abstract

Singular Value Decomposition (SVD) is an important technique in numerical linear algebra, but computing an exact decomposition can be computationally expensive for large matrices. This study investigates whether Randomized SVD can achieve a near-optimal rank-10 approximation using 15 random directions, and examines how power iteration affects approximation accuracy and computational efficiency.

We implement Exact Truncated SVD and Randomized SVD and evaluate them on synthetic matrices with three different singular value distributions: fast decay, slow decay, and a clear spectral gap. Experiments cover three matrix sizes and five power iteration counts: 0, 1, 2, 3, and 5. Approximation quality is evaluated using relative Frobenius error and its ratio to the optimal rank-10 approximation. Execution time and leading singular subspace recovery are also examined.

The results show that increasing the number of power iterations generally improves Frobenius reconstruction accuracy. For all three tested spectral distributions, configurations with two or more power iterations achieve error ratios within 1% of the optimal rank-10 approximation. Fast-decaying spectra and spectra with a clear gap converge more rapidly, whereas slowly decaying spectra require more iterations. However, near-optimal Frobenius reconstruction does not necessarily imply accurate recovery of the leading singular subspace, particularly for slowly decaying spectra. Randomized SVD also runs faster than the dense Exact Truncated SVD baseline in the tested configurations.

These findings demonstrate that 15 random directions can provide effective near-optimal rank-10 Frobenius approximations for the tested matrices. The effectiveness of the method depends on the singular value distribution, and its accuracy must be interpreted in terms of both reconstruction error and subspace recovery.

**Keywords:** Singular Value Decomposition; Randomized SVD; Power Iteration; Random Projection; Low-Rank Approximation

## 1. Introduction

Singular Value Decomposition (SVD) is one of the fundamental tools in numerical linear algebra. It decomposes a matrix into three matrices, revealing important information about its structure, rank, and dominant directions. SVD is widely used in applications such as dimensionality reduction, data compression, image processing, and scientific computing.

However, computing the full SVD of a large matrix can require substantial computational resources. In many practical applications, the complete decomposition is unnecessary. Instead, only a small number of dominant singular components are needed to construct a low-rank approximation. Exact Truncated SVD provides an optimal approximation in the Frobenius norm, but obtaining it still requires computing the full or a substantial part of the decomposition.

Randomized SVD offers an alternative approach. Rather than processing every direction of the original matrix, it uses a random test matrix to identify a low-dimensional subspace that captures most of the matrix's dominant information. The original matrix can then be projected onto this smaller subspace, where a much smaller SVD is performed. This approach can reduce computational costs while maintaining good approximation accuracy.

Nevertheless, the quality of Randomized SVD depends on the singular value distribution of the matrix. When singular values decrease slowly, distinguishing the dominant subspace from the remaining directions can be more difficult. Power iteration can help address this problem by repeatedly amplifying the contribution of dominant singular directions.

The main research question of this project is:

**Can Randomized SVD use only 15 random directions to approximate the top 10 singular components accurately, and how does power iteration influence its accuracy and computational efficiency?**

To investigate this question, we compare Exact Truncated SVD and Randomized SVD on synthetic matrices with different singular value distributions and dimensions. We also examine several power iteration counts to understand the relationship between approximation accuracy, spectral characteristics, and computational cost.

The contributions of this project are threefold. First, we implement and compare Exact Truncated SVD and Randomized SVD. Second, we evaluate how different singular value distributions affect approximation quality. Third, we analyze how power iteration improves approximation accuracy and how this improvement relates to execution time.

## 2. Background and Algorithms

### 2.1 Singular Value Decomposition

For any real matrix \(A \in \mathbb{R}^{m \times n}\), the Singular Value Decomposition (SVD) expresses the matrix as

\[
A = U\Sigma V^T
\]

where:

- \(U \in \mathbb{R}^{m \times m}\) is an orthogonal matrix whose columns are the left singular vectors.
- \(\Sigma \in \mathbb{R}^{m \times n}\) is a diagonal rectangular matrix containing the singular values.
- \(V \in \mathbb{R}^{n \times n}\) is an orthogonal matrix whose columns are the right singular vectors.

The singular values are non-negative and are conventionally arranged in descending order:

\[
\sigma_1 \geq \sigma_2 \geq \cdots \geq \sigma_r \geq 0
\]

where \(r=\min(m,n)\).

The singular values describe the importance of different directions in the matrix. Larger singular values correspond to directions that contribute more strongly to the matrix, while smaller singular values represent less dominant components.

In this project, the first 10 singular components are of primary interest. They represent the dominant low-rank structure that the approximation algorithms aim to capture.

### 2.2 Truncated SVD

Truncated SVD is obtained by retaining only the first \(k\) largest singular values and their corresponding singular vectors. Given the full SVD

\[
A=U\Sigma V^T
\]

the rank-\(k\) approximation is defined as

\[
A_k=U_k\Sigma_k V_k^T
\]

where \(U_k\), \(\Sigma_k\), and \(V_k\) contain only the first \(k\) singular components.

According to the Eckart–Young–Mirsky theorem, the truncated SVD provides the best rank-\(k\) approximation to a matrix under both the Frobenius norm and the spectral norm.

In the Frobenius norm, the approximation error is

\[
\|A-A_k\|_F=
\sqrt{\sum_{j=k+1}^{r}\sigma_j^2}
\]

Therefore, the relative Frobenius error is

\[
E_{\mathrm{optimal}}=
\frac{\sqrt{\sum_{j=k+1}^{r}\sigma_j^2}}
{\sqrt{\sum_{j=1}^{r}\sigma_j^2}}
\]

In our experiments, \(k=10\). Exact Truncated SVD serves as the accuracy baseline for evaluating Randomized SVD. The error ratio is calculated by dividing the relative error of Randomized SVD by the optimal relative error. A ratio close to 1 indicates that the randomized method achieves an approximation close to the optimal rank-10 solution.

### 2.3 Randomized SVD

Randomized SVD approximates the dominant singular components of a matrix by first identifying a low-dimensional subspace through random projection.

Given a matrix \(A \in \mathbb{R}^{m \times n}\), the algorithm generates a random Gaussian test matrix

\[
\Omega \in \mathbb{R}^{n \times l}
\]

where \(l=k+p\). Here, \(k\) is the target rank and \(p\) is the oversampling parameter. In our experiments, \(k=10\) and \(p=5\), so \(l=15\).

The main steps are as follows:

**Step 1: Random projection.**

Multiply the original matrix by the random test matrix:

\[
Y=A\Omega
\]

The resulting matrix \(Y\) contains information about the dominant column space of \(A\).

**Step 2: Orthonormalization.**

Apply QR decomposition to obtain an orthonormal basis:

\[
Y=QR
\]

The columns of \(Q\) form an approximate basis for the range of \(A\).

**Step 3: Matrix compression.**

Project the original matrix onto the lower-dimensional subspace:

\[
B=Q^TA
\]

This produces a smaller matrix \(B\), whose leading singular components approximate those of the original matrix.

**Step 4: Small SVD and reconstruction.**

Compute the SVD of the compressed matrix:

\[
B=\widetilde{U}\Sigma V^T
\]

Then recover the approximate left singular vectors:

\[
U=Q\widetilde{U}
\]

Finally, retain only the first \(k\) singular components to construct the rank-\(k\) approximation:

\[
A_k\approx U_k\Sigma_k V_k^T
\]

By performing the main decomposition on a smaller matrix, Randomized SVD can reduce computational costs compared with computing the full SVD of the original matrix.

### 2.4 Power Iteration

Power iteration is used to improve the quality of the approximate subspace obtained by Randomized SVD. It enhances the contribution of dominant singular directions relative to smaller ones.

Conceptually, after \(q\) power iterations, the sampled matrix can be expressed as

\[
Y=(AA^T)^q A\Omega
\]

where \(q\) is the number of power iterations. Repeated multiplication increases the relative influence of larger singular values, making the dominant subspace easier to identify.

In practice, explicitly forming \(AA^T\) is unnecessary and can be computationally expensive. Instead, the algorithm uses alternating matrix multiplications:

\[
Z=A^TQ
\]

\[
Y=AZ
\]

QR decomposition is applied after each multiplication to maintain numerical stability and prevent the basis vectors from becoming poorly conditioned.

The process is repeated \(q\) times. In our experiments, we test \(q=0,1,2,3,\) and \(5\) to investigate how iteration affects approximation accuracy and execution time.

The effectiveness of power iteration depends on the singular value distribution. When there is a clear spectral gap, the dominant subspace can be identified quickly. When singular values decay slowly, more iterations are generally needed to achieve high accuracy.

However, additional iterations require more matrix multiplications and therefore increase computational costs. This creates a trade-off between approximation accuracy and execution time.

## 3. Experimental Setup

### 3.1 Matrix Generation

To evaluate the performance of the algorithms under different spectral conditions, we generate synthetic matrices with three types of singular value distributions.

Each matrix $A \in \mathbb{R}^{m \times n}$ with $r = \min(m, n)$ is constructed in the form

$$
A = U \Sigma V^T
$$

where $U \in \mathbb{R}^{m \times r}$ and $V \in \mathbb{R}^{n \times r}$ are matrices with orthonormal columns ($U^T U = I_r$ and $V^T V = I_r$; semi-orthogonal when $m \neq n$) generated via reduced QR decomposition of random Gaussian matrices. The diagonal entries of $\Sigma \in \mathbb{R}^{r \times r}$ are prescribed singular values indexed as $j = 1, \dots, r$ (consistent with Section 2.1).

We consider three spectrum types:

**1. Fast-decaying spectrum.**

The singular values decrease exponentially:

$$
\sigma_j = \exp\!\left(-\frac{j-1}{5}\right), \qquad j = 1, \dots, r.
$$

Its rank-10 boundary ratio is $\sigma_{11}/\sigma_{10} = e^{-1/5} \approx 0.8187$, and its dominant components concentrate most of the matrix energy.

**2. Slowly decaying spectrum.**

The singular values decrease according to an inverse square-root law:

$$
\sigma_j = \frac{1}{\sqrt{j}}, \qquad j = 1, \dots, r.
$$

Here $\sigma_{11}/\sigma_{10} = \sqrt{10/11} \approx 0.9535$, making the rank-10 boundary much harder to separate from trailing directions.

**3. Spectrum with a clear gap.**

The first 10 singular values are set to $\sigma_1 = \dots = \sigma_{10} = 1$, while all remaining singular values are set to $\sigma_{11} = \dots = \sigma_r = 0.1$, producing a sharp boundary ratio $\sigma_{11}/\sigma_{10} = 0.1000$.

We test three matrix dimensions:

- $200 \times 100$
- $500 \times 300$
- $1000 \times 800$

These synthetic matrices allow us to examine how matrix dimensions and singular value distributions affect approximation accuracy and computational performance.

### 3.2 Experimental Parameters

The experiments are conducted using the following parameters.

**Target rank and oversampling.**

The target rank is set to $k = 10$, meaning that the algorithms construct a rank-10 approximation. The oversampling parameter is set to $p = 5$, yielding a total sampling dimension of

$$
\ell = k + p = 15.
$$

**Power iteration counts.**

To investigate the effect of power iteration, we test five values:

$$
q \in \{0, 1, 2, 3, 5\}.
$$

Here, $q = 0$ represents basic Randomized SVD without power iteration.

**Matrix configurations.**

We evaluate all three spectrum types (fast decay, slow decay, and clear spectral gap) across all three matrix dimensions:

$$
(200, 100), \quad (500, 300), \quad (1000, 800).
$$

**Repeated experiments.**

For each `(spectrum, matrix_shape)` pair, one fixed synthetic matrix is generated with `seed = 42`, and each algorithm configuration is run three times (with algorithm seeds `42, 43, 44` for Randomized SVD) to capture random projection variability and timing fluctuations while preserving reproducibility. Dense Exact Truncated SVD serves as the reference baseline, while Randomized SVD is evaluated under each power iteration setting, producing $3 \times 3 \times (1 + 5) \times 3 = 162$ experimental records.

### 3.3 Evaluation Metrics

We use three primary evaluation metrics together with rank-10 energy retention to characterize approximation quality and computational efficiency.

**1. Relative Frobenius Error and Energy Retention**

The relative Frobenius error measures the difference between the original matrix $A$ and its rank-10 approximation $\widehat{A}_{10}$:

$$
E_{\mathrm{rel}} = \frac{\|A - \widehat{A}_{10}\|_F}{\|A\|_F}.
$$

A smaller value indicates a closer Frobenius-norm reconstruction of $A$. Because the achievable reconstruction error depends heavily on the singular value tail, we also report the theoretical optimal rank-10 energy retention

$$
\eta_{10} = \frac{\sum_{j=1}^{10} \sigma_j^2}{\sum_{j=1}^{r} \sigma_j^2} = 1 - E_{\mathrm{opt}}^2,
$$

which separates intrinsic low-rank compressibility from randomized algorithm quality.

**2. Error Ratio Compared with the Optimal Approximation**

For synthetic matrices, the theoretical optimal relative Frobenius error is computed directly from the prescribed singular values $\sigma_1, \dots, \sigma_r$ and independently verified using the dense Exact Truncated SVD baseline:

$$
E_{\mathrm{opt}} = \frac{\sqrt{\sum_{j=k+1}^{r} \sigma_j^2}}{\sqrt{\sum_{j=1}^{r} \sigma_j^2}},
$$

where $r = \min(m, n)$ and $k = 10$. We define the Frobenius error ratio as

$$
R_F = \frac{E_{\mathrm{rel}}}{E_{\mathrm{opt}}}.
$$

A ratio close to 1 indicates that Randomized SVD approaches the optimal rank-10 Frobenius approximation. Tiny deviations slightly below 1 (on the order of $10^{-16}$) can occur due to floating-point rounding.

**3. Execution Time**

Execution time is measured in seconds (reported in milliseconds in summary tables for clarity) using Python's `time.perf_counter()` function.

For Randomized SVD, the measured time includes random test matrix generation, matrix multiplications, QR decompositions, the SVD of the compressed matrix $B$, and reconstruction of $\widehat{A}_{10}$. For Exact Truncated SVD, the implemented baseline computes the full economy SVD via `np.linalg.svd(A, full_matrices=False)` (LAPACK `_gesdd`) and then truncates to the leading $k = 10$ components to reconstruct $A_{10}$.

Matrix generation and relative error computation are excluded from the measured execution time. Memory usage and hardware FLOP counts are not directly measured in this study and are left for future investigation.

**4. Supplementary Subspace and Spectral Metrics**

In a supplementary analysis of all 135 randomized runs (`experiments/analyze_subspace_angles.py`), we additionally evaluate whether Frobenius reconstruction optimality translates into accurate recovery of the leading rank-10 singular subspace using the spectral-norm error ratio

$$
R_2 = \frac{\|A - \widehat{A}_{10}\|_2}{\sigma_{11}}
$$

and the maximum principal angles between exact and estimated rank-10 subspaces,

$$
\cos\theta_{\max}^{(U)} = \sigma_{\min}(U_{10}^T \widehat{U}_{10}),
\qquad
\cos\theta_{\max}^{(V)} = \sigma_{\min}(V_{10}^T \widehat{V}_{10}),
$$

computed via `scipy.linalg.subspace_angles` and converted to degrees.

### 3.4 Experimental Environment

The primary experimental dataset (`results/data/experiment_results.csv`, **162 records**) was generated on a local computer running **Windows 11** with an **Intel Core i5-12450H processor** (8 cores, 12 logical processors), **16 GB RAM**, and **Python 3.13.9** using NumPy, Matplotlib, and Pandas.

To verify reproducibility, all 162 experimental records were independently re-executed on a second local environment (**Python 3.10.10**, **NumPy 2.2.6**, **SciPy 1.15.3**, **OpenBLAS 0.3.29**). Under default OpenBLAS threads, all accuracy metrics (`optimal_error`, `relative_error`, and `error_ratio`) matched the original dataset within floating-point precision (maximum observed absolute difference approximately $6.66 \times 10^{-16}$, i.e., $< 6.67 \times 10^{-16}$).

---

## 4. Experimental Results

This section presents the experimental results for dense Exact Truncated SVD and Randomized SVD. We focus on three aspects: approximation accuracy, the influence of singular value distributions, and computational efficiency.

### 4.1 Approximation Accuracy and Energy Retention

To distinguish intrinsic matrix compressibility from algorithm optimality, Table 1 lists the theoretical optimal relative Frobenius error $E_{\mathrm{opt}}$ and retained energy $\eta_{10}$ for all nine test matrices.

| Spectrum | Matrix Size | Optimal Relative Error ($E_{\mathrm{opt}}$) | Retained Energy ($\eta_{10}$) |
| :--- | :--- | :---: | :---: |
| Fast decay | $200 \times 100$ | 0.13534 | 98.17% |
| Fast decay | $500 \times 300$ | 0.13534 | 98.17% |
| Fast decay | $1000 \times 800$ | 0.13534 | 98.17% |
| Slow decay | $200 \times 100$ | 0.65982 | 56.46% |
| Slow decay | $500 \times 300$ | 0.73062 | 46.62% |
| Slow decay | $1000 \times 800$ | 0.77246 | 40.33% |
| Clear gap | $200 \times 100$ | 0.28735 | 91.74% |
| Clear gap | $500 \times 300$ | 0.47414 | 77.52% |
| Clear gap | $1000 \times 800$ | 0.66433 | 55.87% |

*Table 1. Theoretical rank-10 optimal relative Frobenius error and retained energy across all tested synthetic matrices.*

Table 1 highlights an important distinction: on the $1000 \times 800$ slowly decaying matrix, even the exact rank-10 optimum has $E_{\mathrm{opt}} = 0.77246$ and retains only 40.33% of total matrix energy. Consequently, evaluating Randomized SVD requires examining the **Frobenius error ratio** $R_F = E_{\mathrm{rel}} / E_{\mathrm{opt}}$ alongside $E_{\mathrm{rel}}$.

Across all 27 Exact Truncated SVD runs, $R_F = 1.000000$ up to floating-point precision. For Randomized SVD, Table 2 aggregates all 135 randomized runs from `results/data/experiment_results.csv` ($n = 9$ pooled runs per `(spectrum, q)` group across the 3 fixed matrices and 3 projection seeds):

| Spectrum | $q$ | $R_F$ Min–Max (Individual Runs) | $R_F$ Mean $\pm$ Sample Std ($n=9$) | Runs with $R_F \le 1.01$ |
| :--- | :---: | :---: | :---: | :---: |
| Fast decay | 0 | 1.1248–1.5392 | $1.2387 \pm 0.1315$ | 0 / 9 |
| Fast decay | 1 | 1.0001–1.0065 | $1.0012 \pm 0.0020$ | 9 / 9 |
| Fast decay | 2 | 1.0000–1.0001 | $1.0000 \pm 2.2\times 10^{-5}$ | 9 / 9 |
| Fast decay | 3 | 1.0000–1.0000 | $1.0000 \pm 2.8\times 10^{-7}$ | 9 / 9 |
| Fast decay | 5 | 1.0000–1.0000 | $1.0000 \pm 3.6\times 10^{-11}$ | 9 / 9 |
| Slow decay | 0 | 1.1359–1.2038 | $1.1649 \pm 0.0258$ | 0 / 9 |
| Slow decay | 1 | 1.0063–1.0233 | $1.0130 \pm 0.0054$ | 3 / 9 |
| Slow decay | 2 | 1.0011–1.0064 | $1.0027 \pm 0.0016$ | 9 / 9 |
| Slow decay | 3 | 1.0003–1.0034 | $1.0009 \pm 0.0010$ | 9 / 9 |
| Slow decay | 5 | 1.0000–1.0010 | $1.0002 \pm 0.0003$ | 9 / 9 |
| Clear gap | 0 | 1.2402–1.7009 | $1.4052 \pm 0.1609$ | 0 / 9 |
| Clear gap | 1 | 1.0001–1.0004 | $1.0001 \pm 9.6\times 10^{-5}$ | 9 / 9 |
| Clear gap | 2 | 1.0000–1.0000 | $1.0000 \pm 1.2\times 10^{-8}$ | 9 / 9 |
| Clear gap | 3 | 1.0000–1.0000 | $1.0000 \pm 1.1\times 10^{-12}$ | 9 / 9 |
| Clear gap | 5 | 1.0000–1.0000 | $1.0000 \pm <10^{-15}$ | 9 / 9 |

*Table 2. Quantitative summary of Randomized SVD Frobenius error ratios across all 135 randomized runs ($n = 9$ pooled runs per row across 3 matrix sizes and 3 projection seeds). Standard deviations are descriptive sample standard deviations (`ddof = 1`) over pooled observations, not standard errors or within-configuration variance.*

When no power iteration is applied ($q = 0$), none of the 27 observed runs (9 fixed matrices $\times$ 3 projection seeds) falls within 1% of the optimal Frobenius error ($0/27$). At $q = 1$, 21/27 runs satisfy $R_F \le 1.01$ (all fast-decay and clear-gap runs, plus 3/9 slow-decay runs). At each tested value $q \in \{2, 3, 5\}$, **all 27/27 observed runs** achieve $R_F \le 1.01$. Thus, across the tested configurations, $\ell = 15$ random directions with $q \in \{2, 3, 5\}$ consistently yield **near-optimal rank-10 approximations in the Frobenius norm**.

![Relative Frobenius Error Comparison](../../results/figures/relative_error.png)

*Figure 1. Relative Frobenius error comparison under different power iteration counts and singular value distributions. Solid curves plot the mean across three repeated trials per configuration, dashed lines mark the Exact Truncated SVD optimum, and Table 2 summarizes individual-run min–max and pooled sample mean $\pm$ std.*

### 4.2 Comparison of Different Spectrum Types

The approximation behavior varies markedly across the three singular value distributions.

**Fast-decaying spectrum**

With $\sigma_j = \exp(-(j-1)/5)$, the leading 10 components retain 98.17% of total Frobenius energy across all three matrix sizes. Without power iteration ($q = 0$), the individual-run error ratio lies between **1.12 and 1.54** (`1.1248–1.5392`). After one power iteration ($q = 1$), it drops to **1.0001–1.0065**, and with two iterations ($q = 2$) the maximum observed excess Frobenius error ratio is approximately **$7.014 \times 10^{-5}$** ($R_F - 1 < 7.1 \times 10^{-5}$; `1.000000–1.000070`). Further iterations provide negligible additional Frobenius improvement.

**Slowly decaying spectrum**

With $\sigma_j = 1/\sqrt{j}$, adjacent singular values near rank 10 are very close ($\sigma_{11}/\sigma_{10} \approx 0.9535$), making the dominant subspace harder to isolate. Without power iteration ($q = 0$), the individual-run error ratio lies between **1.14 and 1.20** (`1.1359–1.2038`). After one iteration ($q = 1$), it decreases to **1.006–1.023** (`1.0063–1.0233`), and two iterations ($q = 2$) reduce it to **1.001–1.006** (`1.0011–1.0064`). Additional iterations ($q = 3, 5$) continue narrowing the gap toward 1 (`1.000027–1.000954` at $q = 5$). Among the three spectra, slow decay requires the largest number of power iterations.

**Spectrum with a clear gap**

With $\sigma_1 = \dots = \sigma_{10} = 1$ and $\sigma_{11} = \dots = \sigma_r = 0.1$, the flat tail carries substantial aggregate energy as $r$ grows (raising $E_{\mathrm{opt}}$ from 0.28735 at $200\times 100$ to 0.66433 at $1000\times 800$). Without power iteration ($q = 0$), tail components leak heavily into $A\Omega$, yielding individual-run error ratios of **1.24–1.70** (`1.2402–1.7009`)—the worst initial error ratio among all three spectra. However, because $\sigma_{11}/\sigma_{10} = 0.1$, a single power iteration ($q = 1$) collapses the error ratio to **1.00006–1.00037**, and by $q = 2$ the Frobenius error matches the exact optimum to six decimal places.

### 4.3 Effect of Power Iterations

In exact arithmetic (using the reduced/thin SVD with square $\Sigma \in \mathbb{R}^{r \times r}$), $q$ power iterations transform the sampled range as [1, 2]

$$
(AA^T)^q A \Omega = U \Sigma^{2q+1} V^T \Omega,
$$

which suppresses trailing singular components relative to the rank-$k$ boundary by a spectral weight factor of $(\sigma_{k+1}/\sigma_k)^{2q+1}$. At $k = 10$:

- **Clear gap ($\sigma_{11}/\sigma_{10} = 0.1000$):** $(\sigma_{11}/\sigma_{10})^{2q+1}$ drops from $0.1$ ($q = 0$) to $10^{-3}$ ($q = 1$) and $10^{-5}$ ($q = 2$), explaining why one or two iterations suffice.
- **Fast decay ($\sigma_{11}/\sigma_{10} \approx 0.8187$):** higher-index singular values decay exponentially as $e^{-(j-1)(2q+1)/5}$, allowing $q = 1\text{–}2$ iterations to achieve near-optimal Frobenius error.
- **Slow decay ($\sigma_{11}/\sigma_{10} \approx 0.9535$):** $(\sigma_{11}/\sigma_{10})^{2q+1}$ remains $0.867$ at $q = 1$ and $0.788$ at $q = 2$, explaining why accuracy improves more gradually across $q = 1, 2, 3, 5$.

Each additional power iteration requires two extra block matrix multiplications ($A^T Q$ and $A Z$) and two reduced QR decompositions, creating a direct trade-off between approximation accuracy and runtime.

### 4.4 Runtime and Computational Cost Comparison

In addition to approximation accuracy, we compare the execution time of dense Exact Truncated SVD and Randomized SVD. Table 3 summarizes individual-run runtimes (in milliseconds) from `results/data/experiment_results.csv` pooled across all three spectra ($n = 9$ per size for Exact SVD; $n = 45$ per size for Randomized SVD across all five $q$ values):

| Matrix Size | Exact SVD Min–Max (ms, $n=9$) | Exact SVD Median / Mean $\pm$ Std (ms) | Randomized SVD Min–Max (ms, $n=45$) | Randomized SVD Median / Mean $\pm$ Std (ms) |
| :--- | :---: | :---: | :---: | :---: |
| $200 \times 100$ | 16.012–43.799 | 19.742 / $22.063 \pm 8.496$ | 0.411–4.750 | 1.531 / $1.805 \pm 1.017$ |
| $500 \times 300$ | 41.708–242.194 | 103.807 / $136.187 \pm 78.068$ | 1.843–26.408 | 6.262 / $8.630 \pm 6.611$ |
| $1000 \times 800$ | 794.457–948.453 | 883.132 / $874.384 \pm 52.409$ | 7.643–107.700 | 33.248 / $37.439 \pm 22.290$ |

*Table 3. Execution time summary (milliseconds) across individual runs in the primary dataset (`results/data/experiment_results.csv`). Pooled sample standard deviations (`ddof = 1`) aggregate across spectra and (for RSVD) all $q \in \{0,1,2,3,5\}$, and should not be interpreted as within-configuration timing jitter.*

Randomized SVD is consistently faster than the implemented dense Exact Truncated SVD baseline across all tested matrix sizes and power iteration counts. At the representative operating point $q = 2$ (where all 27 runs achieve $R_F \le 1.01$), median runtimes in the primary dataset are `1.550 ms` vs. `19.742 ms` (`200×100`), `6.469 ms` vs. `103.807 ms` (`500×300`), and `36.955 ms` vs. `883.132 ms` (`1000×800`).

From a theoretical matrix-access perspective, using $\ell = 15$ random directions does **not** mean only 15 matrix–vector products: Randomized SVD with $q$ power iterations performs $N_{\mathrm{block}} = 2q + 2$ block multiplications with $A$ or $A^T$ ($A\Omega$, $q$ pairs of $A^T Q$ and $AZ$, and $Q^T A$), corresponding to $N_{\mathrm{MatVec,eq}} = (2q+2)\ell$ equivalent matrix–vector products (30 at $q=0$, 90 at $q=2$, and 180 at $q=5$) and dominant arithmetic cost $O((q+1)mn\ell + (q+1)(m+n)\ell^2 + mnk)$, compared with $O(mn\min(m,n))$ for dense economy SVD.

In the primary 3-repeat multi-threaded dataset, measured runtimes do not always rise monotonically with $q$ (e.g., on $1000 \times 800$ fast decay, median time dips from `39.005 ms` at $q=0$ to `24.647 ms` at $q=3$). Under an archived controlled single-threaded benchmark on Member B's machine (`experiments/benchmark_controlled.py`, `results/controlled/timing_summary.csv`; 1 OpenBLAS thread, 2 warmups, 10 randomized rounds on fast-decay matrices), **median runtime increased strictly monotonically and approximately linearly** across the tested values of $q$ on all three matrix sizes (e.g., on $1000 \times 800$, Exact SVD median `175.490 ms` vs. Randomized SVD rising smoothly from `4.215 ms` at $q=0$ to `8.181 ms` at $q=2$ [`21.5×` median speedup] and `14.306 ms` at $q=5$ [`12.3×`]). These results are consistent with timing variability caused by system scheduling, warmup effects, and BLAS threading, although individual factor contributions were not isolated.

![Running Time Comparison](../../results/figures/running_time.png)

*Figure 2. Runtime comparison between dense Exact Truncated SVD and Randomized SVD under different configurations (mean across three repeated trials per configuration, linear vertical scale).*

### 4.5 Subspace Recovery vs. Frobenius Reconstruction Optimality

To test whether near-optimal Frobenius error ($R_F \approx 1$) implies accurate recovery of the exact leading 10-dimensional singular subspace, we evaluated all 135 primary randomized configurations using $\theta_{\max}^{(U)}$, $\theta_{\max}^{(V)}$, and $R_2$ (`experiments/analyze_subspace_angles.py`, saved in `results/extended/subspace_angles.csv`). Table 4 summarizes the results ($n = 9$ pooled runs per row):

| Spectrum | $q$ | Mean $R_F$ | Max $R_2$ (Spectral) | Mean $\theta_{\max}^{(U)}$ (deg) | Max $\theta_{\max}^{(U)}$ (deg) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Fast decay ($\sigma_{11}/\sigma_{10} = 0.819$) | 0 | 1.2387 | 1.9266 | 31.15 | 78.44 |
| Fast decay | 1 | 1.0012 | 1.0002 | 3.01 | 9.32 |
| Fast decay | 2 | 1.0000 | 1.0000 | 0.31 | 1.015 |
| Fast decay | 3 | 1.0000 | 1.0000 | 0.033 | 0.109 |
| Fast decay | 5 | 1.0000 | 1.0000 | $3.6 \times 10^{-4}$ | $1.2 \times 10^{-3}$ |
| Clear gap ($\sigma_{11}/\sigma_{10} = 0.100$) | 0 | 1.4052 | 9.5269 | 58.61 | 72.21 |
| Clear gap | 1 | 1.0001 | 1.0470 | 1.09 | 1.79 |
| Clear gap | 2 | 1.0000 | 1.0000 | 0.011 | 0.018 |
| Clear gap | 3 | 1.0000 | 1.0000 | $1.1 \times 10^{-4}$ | $1.8 \times 10^{-4}$ |
| Clear gap | 5 | 1.0000 | 1.0000 | $1.1 \times 10^{-8}$ | $1.8 \times 10^{-8}$ |
| Slow decay ($\sigma_{11}/\sigma_{10} = 0.953$) | 0 | 1.1649 | 2.2391 | 80.77 | 88.57 |
| Slow decay | 1 | 1.0130 | 1.1602 | 51.77 | 83.33 |
| Slow decay | 2 | 1.0027 | 1.0849 | 33.64 | 82.40 |
| Slow decay | 3 | 1.0009 | 1.0559 | 21.44 | 69.15 |
| Slow decay | 5 | 1.0002 | 1.0017 | 7.63 | 23.92 |

*Table 4. Comparison of Frobenius error ratio ($R_F$), worst-case spectral-norm error ratio ($R_2$), and maximum left singular subspace principal angle ($\theta_{\max}^{(U)}$, in degrees) across all 135 randomized runs ($n = 9$ per row).*

Four findings stand out clearly:

1. **Approximately geometric decay in the small-angle regime (clear gap & fast decay):** For the clear-gap spectrum, each additional power iteration reduces the relative spectral weight at the rank-10 boundary by $(\sigma_{11}/\sigma_{10})^2 = 10^{-2}$. Consistent with this mechanism, once the small-angle regime is reached ($q \ge 1$), the observed maximum principal angle shrinks by approximately two orders of magnitude per iteration (e.g., from `1.79 deg` at $q=1$ to `0.018 deg` at $q=2$ and `1.8 × 10^-8 deg` at $q=5$; note the initial $q=0 \to 1$ drop ratio is `0.0247` due to large-angle geometry). For fast-decay matrices at $q = 2$, the maximum observed left principal angle is approximately `1.015 deg` ($< 1.02\,\mathrm{deg}$, mean `0.31 deg`).
2. **Striking divergence on slowly decaying spectra:** Although all 9/9 slow-decay runs at $q = 2$ satisfy $R_F \le 1.0064$ (within 0.64% of optimal Frobenius error), their maximum left principal angles span **`15.60–82.40 deg`** (median `25.26 deg`, mean `33.64 deg`). In the worst individual run (`200 × 100`, `q = 2`, `repeat = 1`, `seed = 42`), $R_F = 1.006358$ (+0.64% excess Frobenius error), yet the leading left and right subspaces exhibit maximum principal angles of **`82.40 deg`** ($\sin \theta_{\max}^{(U)} = 0.991$) and **`81.71 deg`** (meaning at least one principal vector pair is nearly orthogonal, while the remaining nine principal angles range from `0.04 deg` to `16.34 deg`), alongside $R_2 = 1.0849$ (+8.49%). Even at $q = 5$ ($R_F = 1.000954$), $\theta_{\max}^{(U)}$ still reaches `23.92 deg`.
3. **Sensitivity check excluding the shared initial seed:** Because `repeat = 1` shares `seed = 42` with matrix generation, we verified the remaining 6 slow-decay runs at $q = 2$ (`repeat = 2, 3`, `seed = 43, 44`). Their maximum left principal angles still range from **`15.60 deg` to `51.55 deg`** (median `22.95 deg`, mean `26.58 deg`); for example, `1000 × 800` at `seed = 44` yields $R_F = 1.003020$ (+0.30%) yet $\theta_{\max}^{(U)} = 51.55\,\mathrm{deg}$. Thus, the decoupling between Frobenius optimality and subspace recovery is not merely an artifact of seed reuse.
4. **Analytical illustration (not an additional RSVD trial):** Why can a nearly orthogonal direction barely perturb Frobenius error? Suppose we keep the first nine exact singular components of $A_{10}$ but replace $(\sigma_{10}, u_{10}, v_{10})$ with $(\sigma_{11}, u_{11}, v_{11})$:

$$
\widetilde{A}_{10} = \sum_{j=1}^{9} \sigma_j u_j v_j^T + \sigma_{11} u_{11} v_{11}^T.
$$

Then the two 10-dimensional subspaces have $\theta_{\max} = 90^\circ$ (one exact principal direction is completely orthogonal), while the Frobenius error ratio is

$$
R_F = \sqrt{1 + \frac{\sigma_{10}^2 - \sigma_{11}^2}{\sum_{j=11}^{r} \sigma_j^2}}.
$$

For our $200 \times 100$ slowly decaying spectrum ($\sigma_j = 1/\sqrt{j}$), this yields $R_F \approx 1.002011$ (only **+0.201%** excess Frobenius error for a **$90^\circ$** principal-angle error). Therefore, **$\ell = 15$ directions with $q = 2$ suffice for near-optimal Frobenius low-rank reconstruction across all tested matrices, whereas faithful subspace recovery on slowly decaying spectra requires substantially more power iterations (or larger oversampling).**

![Frobenius Optimality vs Subspace Recovery](../../results/extended/subspace_vs_frobenius.png)

*Figure 3. Excess Frobenius error ratio $(R_F - 1)$ on a log scale (top; values below $10^{-12}$ are clipped for visualization only) versus maximum left singular subspace principal angle $\theta_{\max}^{(U)}$ (bottom). Curves represent means over three projection seeds per matrix; the highlighted star denotes an individual run (`200 × 100`, `q = 2`, run 1) rather than a group mean.*

---

## 5. Discussion and Limitations

The experimental results provide several important observations about Randomized SVD and power iteration.

First, oversampling with $\ell = 15$ ($p = 5$ extra random directions beyond $k = 10$) combined with $q \in \{2, 3, 5\}$ power iterations yields rank-10 approximations within 1% of the optimal Frobenius error across all 27 observed runs (9 fixed matrices $\times$ 3 projection seeds) at each tested $q$. Second, the singular value distribution strongly governs both intrinsic rank-10 compressibility (energy retention $\eta_{10}$) and convergence speed: clear-gap and fast-decay spectra converge rapidly within $q = 1\text{–}2$ iterations, whereas slowly decaying spectra require more iterations [1, 2]. Third, power iteration introduces a clear accuracy–cost trade-off because each iteration adds two block matrix passes over $A$ and two QR factorizations.

Despite these results, this study has several limitations that bound how its conclusions should be interpreted:

**1. Frobenius reconstruction optimality vs. leading subspace recovery.**

A Frobenius error ratio $R_F \approx 1$ measures low-rank reconstruction quality, not necessarily accurate recovery of the exact leading 10-dimensional singular subspace. When singular values near the truncation boundary are close (e.g., $\sigma_{11}/\sigma_{10} \approx 0.9535$ under slow decay), mixing trailing directions near rank 10 causes only a tiny penalty in Frobenius norm while potentially leaving large principal angles between the true and estimated subspaces (up to $82.40^\circ$ at $q = 2$, and $51.55^\circ$ even when excluding the shared initial seed).

**2. Dense SVD baseline rather than iterative partial SVD.**

Our Exact Truncated SVD baseline computes the full economy SVD via LAPACK `_gesdd` (`np.linalg.svd(..., full_matrices=False)`) and then truncates to rank 10. Therefore, the observed speedup demonstrates an advantage over dense SVD-then-truncate rather than over all deterministic partial SVD solvers (such as Krylov/Lanczos methods like `scipy.sparse.linalg.svds`).

**3. Synthetic matrices and limited dimensions.**

All experiments use synthetic matrices up to $1000 \times 800$ with prescribed singular value distributions. While ideal for controlled spectral analysis, future work should validate performance on larger matrices and real-world datasets (e.g., imaging, text, or scientific computing data).

**4. Limited repetitions, multi-threaded timing jitter, and seed reuse.**

Each primary configuration was repeated only three times without warmup under default multi-threaded BLAS, causing non-monotonic timing fluctuations in individual runs. In addition, the original script initialized both matrix generation and the first randomized trial (`repeat = 1`) with `seed = 42`, creating an overlap in the initial Gaussian stream; future benchmarks should use independent `SeedSequence.spawn` streams and larger repetition counts.

**5. Unmeasured memory consumption and hardware FLOP counts.**

This study evaluates relative Frobenius error, error ratio, energy retention, execution time, and theoretical block-pass complexity. Direct process-level peak memory and hardware performance counters are not measured and remain for future work.

**6. Non-uniqueness of individual singular vectors in the spectral-gap case.**

In the spectral-gap experiment, the first 10 singular values are identical ($\sigma_1 = \dots = \sigma_{10} = 1$). Consequently, individual singular vectors within the leading 10-dimensional subspace are only defined up to an orthogonal rotation, so approximation quality must be assessed via the reconstructed matrix or subspace angles rather than element-wise vector comparison.

---

## 6. Conclusion

This study investigates whether Randomized SVD can provide an effective rank-10 approximation using 15 random directions, and how power iteration influences approximation accuracy and computational efficiency.

The experimental results show that Randomized SVD can achieve Frobenius reconstruction errors close to the optimal rank-10 truncated SVD. The degree of improvement depends on the singular value distribution. For matrices with fast-decaying spectra or a clear spectral gap, one or two power iterations are generally sufficient to obtain near-optimal reconstruction accuracy. Slowly decaying spectra require more iterations because the singular values near the rank-10 boundary are closer to each other.

The results also reveal an important distinction between reconstruction accuracy and subspace recovery. A near-optimal Frobenius error does not necessarily guarantee accurate recovery of the leading singular subspace. In particular, some slowly decaying cases exhibit large principal angles even when their Frobenius error ratios are close to one. Therefore, both reconstruction error and subspace angles should be considered when evaluating Randomized SVD.

In terms of computational efficiency, Randomized SVD runs faster than the dense Exact Truncated SVD baseline for the tested matrix sizes. However, increasing the number of power iterations introduces additional matrix multiplications and QR decompositions. Choosing the number of iterations therefore involves a trade-off between approximation accuracy and computational cost.

Overall, using 15 random directions provides an effective near-optimal rank-10 Frobenius approximation for the synthetic matrices considered in this study. This conclusion is limited to the tested matrix dimensions and spectral distributions and does not imply universally accurate leading-subspace recovery.

Future work will investigate larger matrices and real-world datasets, increase the number of experimental repetitions, and evaluate additional computational costs, including memory consumption.

---

## References

[1] Halko, N., Martinsson, P. G., and Tropp, J. A. (2011). Finding Structure with Randomness: Probabilistic Algorithms for Constructing Approximate Matrix Decompositions. *SIAM Review*, 53(2), 217–288. https://doi.org/10.1137/090771806

[2] Martinsson, P. G., and Tropp, J. A. (2020). Randomized Numerical Linear Algebra: Foundations and Algorithms. *Acta Numerica*, 29, 403–572. https://doi.org/10.1017/S0962492920000021

[3] Golub, G. H., and Van Loan, C. F. (2013). *Matrix Computations* (4th ed.). Johns Hopkins University Press.
