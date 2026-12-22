# Experimental Analysis

## 1. Experimental Objective

This experiment investigates how effectively Randomized Singular Value Decomposition (Randomized SVD) approximates the top 10 singular components of a matrix using only 15 random directions.

We compare Exact Truncated SVD with Randomized SVD under different power iteration counts. The main objectives are:

- Evaluate the approximation accuracy of Randomized SVD.
- Investigate how different singular value distributions affect approximation quality.
- Analyze how power iterations improve accuracy.
- Compare the computational efficiency of Randomized SVD and Exact SVD.

## 2. Experimental Settings

The experiments use three types of synthetic matrices with different singular value distributions:

- **Fast decay:** Singular values decrease exponentially.
- **Slow decay:** Singular values decrease according to an inverse square-root function.
- **Clear spectral gap:** The first 10 singular values are equal to 1, while the remaining singular values are equal to 0.1.

The main experimental parameters are:

| Parameter | Value |
|---|---|
| Target rank (k) | 10 |
| Oversampling dimension (l) | 15 |
| Power iteration counts (q) | 0, 1, 2, 3, 5 |
| Matrix sizes | 200×100, 500×300, 1000×800 |
| Spectrum types | Fast decay, Slow decay, Clear spectral gap |
| Repeated runs | 3 |

The approximation accuracy is evaluated using the relative Frobenius error:

\[
E=\frac{\|A-A_k\|_F}{\|A\|_F}
\]

where \(A\) is the original matrix and \(A_k\) is its rank-10 approximation.

We also use the error ratio:

\[
R=\frac{E_{\mathrm{Randomized}}}{E_{\mathrm{Optimal}}}
\]

A ratio close to 1 indicates that Randomized SVD achieves an approximation close to the optimal rank-10 truncated SVD.

Runtime is measured for the corresponding algorithm implementations, including the main operations required to compute the approximation.

## 3. Accuracy Analysis

### 3.1 Overall Accuracy

The experimental results show that approximation accuracy depends strongly on the singular value distribution and the number of power iterations.

Exact Truncated SVD achieves the optimal rank-10 approximation error, with an error ratio approximately equal to 1.

Randomized SVD generally produces a larger error when no power iteration is used. However, increasing the number of power iterations significantly improves its approximation accuracy.

### 3.2 Comparison of Different Spectrum Types

**Fast-decaying spectrum**

For fast-decaying spectra, Randomized SVD already provides a reasonable approximation with q = 0. Its error ratio is approximately 1.12–1.54.

After one power iteration, the error ratio decreases to approximately 1.0001–1.0065. With two or more iterations, the approximation is extremely close to the optimal result.

This indicates that rapidly decreasing singular values allow Randomized SVD to capture the dominant singular components efficiently.

**Slowly decaying spectrum**

For slowly decaying spectra, the approximation is more challenging.

With q = 0, the error ratio is approximately 1.13–1.20. After one iteration, it decreases to approximately 1.008–1.023.

Further power iterations continue to improve accuracy. The results show that slowly decaying spectra generally require more iterations to approach the optimal approximation.

**Spectrum with a clear spectral gap**

For matrices with a clear spectral gap, the initial approximation is relatively less accurate, with an error ratio of approximately 1.21–1.70 when q = 0.

However, after only one power iteration, the error ratio decreases to approximately 1.00006–1.00037. With additional iterations, the result becomes almost identical to the optimal approximation.

This demonstrates that a clear spectral gap enables rapid convergence of the approximate dominant subspace.

### 3.3 Effect of Power Iterations

The comparison across all three spectrum types demonstrates that power iterations improve the ability of Randomized SVD to identify the dominant singular subspace.

The improvement is particularly significant during the first few iterations.

The results also reveal an important difference between spectrum types: fast-decaying and clear-gap spectra achieve near-optimal accuracy with relatively few iterations, while slowly decaying spectra benefit from additional iterations.

Overall, the experiments support the theoretical expectation that power iteration amplifies the contribution of dominant singular directions relative to smaller singular directions.

![Relative Frobenius Error Comparison](../../results/figures/relative_error.png)

*Figure 1. Relative Frobenius error under different power iteration counts and spectrum types.*

## 4. Runtime Analysis

Randomized SVD reduces computational cost by projecting the original matrix into a lower-dimensional subspace before performing SVD.

The measured runtime results show a clear efficiency advantage for Randomized SVD in the tested configurations.

| Matrix size | Exact SVD runtime | Randomized SVD runtime |
|---|---:|---:|
| 200×100 | 0.016–0.044 s | 0.0004–0.0034 s |
| 500×300 | 0.04–0.24 s | 0.002–0.026 s |
| 1000×800 | 0.79–0.95 s | 0.008–0.11 s |

These ranges summarize the observed runtimes across the tested configurations and power iteration counts.

As the matrix size increases, the computational advantage of using a lower-dimensional approximation becomes more apparent.

Increasing the number of power iterations introduces additional matrix multiplications and QR decompositions. Therefore, higher iteration counts generally require more computation.

However, the measured runtimes are not strictly monotonic because of system load, caching, and other timing variations.

Consequently, the results should be interpreted as evidence of an efficiency advantage under the current experimental environment, rather than as universal speedup guarantees.

![Running Time Comparison](../../results/figures/running_time.png)

*Figure 2. Runtime comparison between Exact SVD and Randomized SVD under different configurations.*

## 5. Discussion and Limitations

Several important observations can be drawn from the experiments:

1. **The spectrum matters:** The singular value distribution strongly influences the initial approximation accuracy and convergence behavior.
2. **Power iteration improves accuracy:** A small number
