# Experimental Analysis

## 1. Experimental Objective

This experiment investigates how effectively Randomized SVD approximates the top 10 singular components of a matrix using 15 random directions.

We compare Exact Truncated SVD with Randomized SVD under different power iteration counts.

## 2. Experimental Settings

- Target rank: k = 10
- Oversampling dimension: l = 15
- Power iteration counts: q = 0, 1, 2, 3, 5
- Matrix sizes: 200×100, 500×300, 1000×800
- Spectrum types: Fast decay, Slow decay, Clear spectral gap
- Repeated runs: 3

## 3. Accuracy Analysis

The experimental results indicate that the approximation accuracy depends strongly on the singular value distribution.

For fast-decaying spectra, Randomized SVD achieves relatively good approximation accuracy with a small number of power iterations.

For slowly decaying spectra, the approximation error is larger, and additional power iterations are helpful.

For matrices with a clear spectral gap, power iteration significantly improves the approximation quality.

## 4. Runtime Analysis

Randomized SVD generally reduces computational cost by projecting the original matrix into a lower-dimensional subspace.

Increasing the number of power iterations improves accuracy but also increases computation time.

Therefore, choosing the number of power iterations requires balancing accuracy and efficiency.

## 5. Preliminary Conclusion

The experiments suggest that 15 random directions can provide a useful approximation to the top 10 singular components.

However, approximation quality depends on the spectrum of the matrix and the number of power iterations.

Randomized SVD offers a practical trade-off between approximation accuracy and computational efficiency.
