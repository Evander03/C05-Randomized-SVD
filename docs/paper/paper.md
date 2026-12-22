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

### 3.4 Experimental Environment

## 4. Experimental Results

### 4.1 Approximation Accuracy

### 4.2 Comparison of Different Spectrum Types

### 4.3 Effect of Power Iterations

### 4.4 Runtime Comparison

## 5. Discussion and Limitations

## 6. Conclusion

## References
