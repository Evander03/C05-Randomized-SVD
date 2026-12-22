# Can 15 Random Directions Approximate the Top 10 Singular Components?

## Randomized SVD and Power Iteration: An Experimental Study

**Course:** analysis and computation of high-dimensional data

**Project Type:** Final Research Project

**Authors:** Zhang Zelong, Wang Wenjie

**Date:** December 2026

---

## Abstract

Singular Value Decomposition (SVD) is an important technique in numerical linear algebra, but computing an exact decomposition can be computationally expensive for large matrices. This study investigates whether Randomized SVD can accurately approximate the top 10 singular components of a matrix using only 15 random directions, and examines how power iteration affects approximation accuracy and computational efficiency.

We implement Exact Truncated SVD and Randomized SVD and evaluate them on synthetic matrices with three different singular value distributions: fast decay, slow decay, and a clear spectral gap. Experiments are conducted on three matrix sizes, with power iteration counts of 0, 1, 2, 3, and 5. Approximation quality is measured using relative Frobenius error and the error ratio compared with the optimal rank-10 approximation. Execution time is also recorded.

The results show that Randomized SVD approaches the accuracy of Exact Truncated SVD as the number of power iterations increases. Matrices with fast-decaying spectra or a clear spectral gap generally converge more rapidly, while slowly decaying spectra require more iterations. Randomized SVD also demonstrates lower execution time in the tested configurations.

These findings suggest that Randomized SVD provides an effective balance between approximation accuracy and computational efficiency for the matrices considered in this study.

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

Each matrix is constructed using the form

\[
A=U\Sigma V^T
\]

where \(U\) and \(V\) are orthogonal matrices generated through QR decomposition of random Gaussian matrices. The diagonal entries of \(\Sigma\) are prescribed singular values.

We consider three spectrum types:

**1. Fast-decaying spectrum.**

The singular values decrease exponentially:

\[
\sigma_i=\exp(-i/5)
\]

This distribution represents matrices whose dominant singular components contain most of the matrix information.

**2. Slowly decaying spectrum.**

The singular values decrease according to

\[
\sigma_i=\frac{1}{\sqrt{i+1}}
\]

This distribution makes it more difficult to distinguish the dominant singular components from the remaining components.

**3. Spectrum with a clear gap.**

The first 10 singular values are set to 1, while all remaining singular values are set to 0.1. This creates a clear spectral gap between the target subspace and the remaining directions.

We test three matrix dimensions:

- \(200\times100\)
- \(500\times300\)
- \(1000\times800\)

These synthetic matrices allow us to examine how matrix size and singular value distribution affect approximation accuracy and computational performance.

### 3.2 Experimental Parameters

The experiments are conducted using the following parameters.

**Target rank and oversampling.**

The target rank is set to \(k=10\), meaning that the algorithms aim to preserve the first 10 singular components. The oversampling parameter is set to \(p=5\). Therefore, the number of random directions is

\[
l=k+p=15.
\]

**Power iteration counts.**

To investigate the effect of power iteration, we test five different values:

\[
q\in\{0,1,2,3,5\}.
\]

Here, \(q=0\) represents Randomized SVD without power iteration.

**Matrix configurations.**

We evaluate three spectrum types (fast decay, slow decay, and clear spectral gap) across three matrix dimensions:

\[
(200,100),\quad(500,300),\quad(1000,800).
\]

**Repeated experiments.**

Each experimental configuration is repeated three times to reduce the influence of random variation and timing fluctuations. We use fixed random seeds to make matrix generation and algorithm initialization reproducible.

The Exact Truncated SVD serves as the reference method, while Randomized SVD is evaluated under each power iteration setting.

### 3.3 Evaluation Metrics

We use three metrics to evaluate the approximation quality and computational efficiency of the algorithms.

**1. Relative Frobenius Error**

The relative Frobenius error measures the difference between the original matrix \(A\) and its rank-10 approximation \(\hat{A}_{10}\):

\[
E_{\mathrm{rel}}=
\frac{\|A-\hat{A}_{10}\|_F}{\|A\|_F}.
\]

A smaller value indicates a more accurate approximation.

**2. Error Ratio Compared with the Optimal Approximation**

The optimal relative error is obtained from the exact rank-10 truncated SVD:

\[
E_{\mathrm{opt}}=
\frac{\sqrt{\sum_{j=k+1}^{r}\sigma_j^2}}
{\sqrt{\sum_{j=1}^{r}\sigma_j^2}},
\]

where \(r=\min(m,n)\) and \(k=10\).

We calculate the error ratio as

\[
R_{\mathrm{error}}=
\frac{E_{\mathrm{rel}}}{E_{\mathrm{opt}}}.
\]

A ratio close to 1 indicates that Randomized SVD achieves an approximation close to the optimal rank-10 solution. Small deviations from 1 may occur because of floating-point rounding.

**3. Execution Time**

Execution time is measured in seconds using Python's `time.perf_counter()` function.

For Randomized SVD, the measured time includes random test matrix generation, QR decomposition, matrix multiplications, the SVD of the compressed matrix, and reconstruction of the low-rank approximation. For Exact Truncated SVD, it includes the full SVD computation and reconstruction of the rank-10 approximation.

Matrix generation is excluded from the algorithm execution time. The calculation of the relative error is also excluded from the measured time.

Memory usage and detailed matrix multiplication costs are not directly measured in this study and are left for future investigation.

### 3.4 Experimental Environment

All experiments were conducted on a local computer running **Windows 11 Home (Chinese version, 25H2, OS Build 26200.8655)**. The hardware configuration includes an **Intel Core i5-12450H processor** with 8 cores and 12 logical processors, and **16 GB of RAM**.

The experiments were implemented in **Python 3.13.9**, using NumPy for numerical computations, Matplotlib for visualization, and Pandas for data processing. The experimental results were saved in CSV format, with a total of **162 experimental records**.

The CPU model, core configuration, memory capacity, operating system version, and Python version are reported to provide a reproducible description of the experimental environment. The specific numerical library backend and other low-level hardware details were not separately recorded.

---

## 4. Experimental Results

This section presents the experimental results for Exact Truncated SVD and Randomized SVD. We focus on three aspects: approximation accuracy, the influence of singular value distributions, and computational efficiency.

### 4.1 Approximation Accuracy

The experiments show that Randomized SVD can approximate the leading 10 singular components using only 15 random directions. However, its accuracy depends strongly on the number of power iterations.

When no power iteration is applied (\(q=0\)), the approximation error is noticeably higher than the optimal rank-10 error. This indicates that a basic random projection does not always capture the dominant singular subspace accurately enough.

As the number of power iterations increases, the error ratio approaches 1. This means that the approximation produced by Randomized SVD becomes increasingly close to the optimal rank-10 approximation obtained by Exact Truncated SVD.

For example, in the fast-decay and spectral-gap cases, one power iteration already produces an approximation very close to the optimal result. In the slow-decay case, more iterations are generally required to achieve a similar level of accuracy.

The Exact Truncated SVD results provide a reference for the optimal approximation. Its measured error ratio is approximately 1, with very small deviations caused by floating-point precision.

Overall, the results demonstrate that 15 random directions are sufficient to obtain highly accurate approximations for the tested matrices when an appropriate number of power iterations is used.

![Relative Frobenius Error Comparison](../../results/figures/relative_error.png)

*Figure 1. Relative Frobenius error comparison under different power iteration counts and singular value distributions.*

### 4.2 Comparison of Different Spectrum Types

The approximation performance varies across the three singular value distributions.

**Fast-decaying spectrum**

For the fast-decaying spectrum, the singular values decrease exponentially. The dominant singular components contain most of the matrix energy, making the leading subspace relatively easy to identify.

Without power iteration, the error ratio is approximately between 1.12 and 1.54 across the tested configurations. After one iteration, it decreases to approximately 1.0001–1.0065. With two iterations, the ratio is already extremely close to 1, and further iterations provide only small additional improvements.

This result indicates that Randomized SVD performs particularly well when the singular values decay rapidly.

**Slowly decaying spectrum**

For the slowly decaying spectrum, the singular values decrease according to

\[
\sigma_i=\frac{1}{\sqrt{i+1}}.
\]

The difference between the leading singular values and the remaining singular values is relatively small. Consequently, identifying the dominant subspace is more difficult.

Without power iteration, the error ratio is approximately between 1.13 and 1.20. After one iteration, it decreases to approximately 1.008–1.023. Two iterations further reduce it to approximately 1.001–1.006.

Additional iterations continue to improve the approximation, with five iterations producing results closer to the optimal rank-10 solution.

Among the three spectrum types, this case generally requires more power iterations to achieve high accuracy.

**Spectrum with a clear gap**

In the spectral-gap case, the first 10 singular values are set to 1, while the remaining singular values are set to 0.1.

This creates a clear separation between the target subspace and the remaining directions. Although the approximation error without power iteration is relatively high, with an error ratio of approximately 1.21–1.70, one power iteration reduces the ratio to approximately 1.00006–1.00037.

After two iterations, the approximation is already very close to the optimal result. Further iterations provide only marginal improvements.

This demonstrates that a clear spectral gap significantly helps Randomized SVD identify the dominant subspace.

In summary, the spectral-gap and fast-decay cases converge more rapidly than the slowly decaying case. The results confirm that the singular value distribution is an important factor affecting randomized low-rank approximation.

### 4.3 Effect of Power Iterations

Power iteration improves approximation accuracy by repeatedly amplifying the contribution of dominant singular directions relative to smaller ones.

The experimental results show a consistent trend: increasing the number of power iterations generally reduces the approximation error.

For fast-decaying and spectral-gap matrices, most of the accuracy improvement occurs after the first one or two iterations. Further iterations produce only limited gains because the approximation is already close to the optimal result.

For slowly decaying matrices, the improvement is more gradual. Additional iterations continue to reduce the error ratio, showing that more computational effort is needed to distinguish the leading singular subspace from the remaining directions.

However, power iteration also increases computational cost. Each additional iteration requires more matrix multiplications and QR decompositions.

Therefore, the choice of the iteration count should balance approximation accuracy and execution time. In the tested experiments, one or two iterations are sufficient for the fast-decay and spectral-gap cases, while the slowly decaying case benefits from more iterations.

These observations support the conclusion that power iteration is an effective technique for improving the accuracy of Randomized SVD, especially when the singular values decay slowly.

### 4.4 Runtime Comparison

In addition to approximation accuracy, we compare the execution time of Exact Truncated SVD and Randomized SVD.

The results show that Randomized SVD is faster than Exact Truncated SVD for all tested matrix sizes and configurations.

For the \(200\times100\) matrices, Exact Truncated SVD takes approximately 0.016–0.044 seconds, while Randomized SVD takes approximately 0.0004–0.0034 seconds.

For the \(500\times300\) matrices, Exact Truncated SVD takes approximately 0.04–0.24 seconds, compared with approximately 0.002–0.026 seconds for Randomized SVD.

For the largest \(1000\times800\) matrices, Exact Truncated SVD takes approximately 0.79–0.95 seconds, while Randomized SVD takes approximately 0.008–0.11 seconds.

These measurements indicate that Randomized SVD can substantially reduce execution time in the tested configurations.

The runtime of Randomized SVD generally increases as the number of power iterations increases, because additional matrix multiplications and QR decompositions are required. However, the measured times do not always increase strictly with every iteration. This is likely related to timing fluctuations, CPU scheduling, caching, and numerical library behavior.

![Running Time Comparison](../../results/figures/running_time.png)

*Figure 2. Runtime comparison between Exact Truncated SVD and Randomized SVD under different configurations.*

Overall, Randomized SVD achieves a favorable balance between approximation accuracy and execution time. It provides substantial time savings while maintaining accuracy close to the optimal rank-10 approximation when an appropriate number of power iterations is selected.

---

## 5. Discussion and Limitations

The experimental results provide several important observations about Randomized SVD and power iteration.

First, the number of random directions plays an important role in approximation quality. In this study, we use 15 random directions to approximate the leading 10 singular components. The five additional directions provide oversampling, which helps improve the quality of the sampled subspace.

Second, the singular value distribution strongly affects the performance of Randomized SVD. Fast-decaying spectra and clear spectral gaps make the dominant subspace easier to identify. Slowly decaying spectra require more power iterations to achieve comparable accuracy. This observation is consistent with the theoretical understanding of randomized range finding and subspace iteration [1, 2].

Third, power iteration provides an effective way to improve approximation accuracy. However, additional iterations increase computational cost. The best iteration count therefore depends on the required accuracy and the computational resources available.

Despite these positive results, this study has several limitations.

**1. Synthetic matrices.**

All experiments are conducted on synthetic matrices with predefined singular value distributions. Although these matrices allow us to study different spectral properties under controlled conditions, they may not fully represent real-world data. Future work could evaluate the algorithms on practical datasets from image processing, scientific computing, or machine learning.

**2. Limited matrix sizes.**

The experiments consider three matrix dimensions, with the largest matrix being \(1000\times800\). These sizes are useful for comparing the algorithms, but they are not sufficiently large to establish their performance on extremely large matrices.

**3. Limited repetitions.**

Each experimental configuration is repeated only three times. Although fixed random seeds improve reproducibility, a larger number of repetitions would provide more reliable statistical estimates of approximation error and execution time.

**4. Hardware-dependent runtime measurements.**

Execution time depends on the CPU, memory, numerical libraries, and system workload. Since detailed hardware specifications and the numerical library backend were not recorded, the measured runtime differences should not be generalized to all computing environments.

**5. Incomplete performance evaluation.**

This study measures relative Frobenius error, error ratio, and execution time. Memory usage and detailed matrix multiplication costs are not directly measured. Including these metrics would provide a more comprehensive evaluation of computational efficiency.

**6. Non-uniqueness of singular vectors in the spectral-gap case.**

In the spectral-gap experiment, the first 10 singular values are identical. Consequently, individual singular vectors within the leading subspace are not uniquely determined. Therefore, approximation quality is evaluated through the reconstructed matrix and its Frobenius error rather than by comparing individual singular vectors.

These limitations suggest several directions for future work, including testing real-world datasets, increasing matrix dimensions, performing more repetitions, and evaluating memory consumption and computational costs in greater detail.

---

## 6. Conclusion

This study investigates whether Randomized SVD can approximate the leading 10 singular components of a matrix using only 15 random directions. We also examine how power iteration affects approximation accuracy and computational efficiency.

The experimental results show that Randomized SVD can achieve approximation accuracy close to the optimal rank-10 truncated SVD. However, its performance depends on the singular value distribution.

For matrices with fast-decaying spectra or a clear spectral gap, one or two power iterations are generally sufficient to obtain highly accurate approximations. For slowly decaying spectra, more iterations are needed to achieve comparable accuracy.

The experiments also demonstrate that Randomized SVD requires substantially less execution time than Exact Truncated SVD for the tested matrix sizes. Although additional power iterations increase computational cost, they can significantly improve approximation quality.

Therefore, the answer to our research question is positive: using 15 random directions can provide an effective approximation of the leading 10 singular components for the tested matrices. By combining random projection with power iteration, Randomized SVD achieves a useful balance between accuracy and computational efficiency.

Future work will focus on evaluating larger matrices and real-world datasets, increasing the number of experimental repetitions, and measuring additional computational costs such as memory usage.

---

## References

[1] Halko, N., Martinsson, P. G., and Tropp, J. A. (2011). Finding Structure with Randomness: Probabilistic Algorithms for Constructing Approximate Matrix Decompositions. *SIAM Review*, 53(2), 217–288. https://doi.org/10.1137/090771806

[2] Martinsson, P. G., and Tropp, J. A. (2020). Randomized Numerical Linear Algebra: Foundations and Algorithms. *Acta Numerica*, 29, 403–572. https://doi.org/10.1017/S0962492920000021

[3] Golub, G. H., and Van Loan, C. F. (2013). *Matrix Computations* (4th ed.). Johns Hopkins University Press.
