# Can 15 Random Directions Approximate the Top 10 Singular Components?

## Randomized SVD and Power Iteration: An Experimental Study

**Course:** C05

**Project Type:** Final Research Project

**Authors:** Evander Zhang, Wang Wenjie

**Date:** December 2026

---

## Abstract

Singular Value Decomposition (SVD) is an important technique in numerical linear algebra, but computing an exact decomposition can be computationally expensive for large matrices. This study investigates whether Randomized SVD can accurately approximate the top 10 singular components of a matrix using only 15 random directions, and examines how power iteration affects approximation accuracy and computational efficiency.

We implement Exact Truncated SVD and Randomized SVD and evaluate them on synthetic matrices with three different singular value distributions: fast decay, slow decay, and a clear spectral gap. Experiments are conducted on three matrix sizes, with power iteration counts of 0, 1, 2, 3, and 5. Approximation quality is measured using relative Frobenius error and the error ratio compared with the optimal rank-10 approximation. Execution time is also recorded.

The results show that Randomized SVD approaches the accuracy of Exact Truncated SVD as the number of power iterations increases. Matrices with fast-decaying spectra or a clear spectral gap generally converge more rapidly, while slowly decaying spectra require more iterations. Randomized SVD also demonstrates lower execution time in the tested configurations.

These findings suggest that Randomized SVD provides an effective balance between approximation accuracy and computational efficiency for the matrices considered in this study.

**Keywords:** Singular Value Decomposition; Randomized SVD; Power Iteration; Random Projection; Low-Rank Approximation

## 1. Introduction

## 2. Background and Algorithms

### 2.1 Singular Value Decomposition

### 2.2 Truncated SVD

### 2.3 Randomized SVD

### 2.4 Power Iteration

## 3. Experimental Setup

### 3.1 Matrix Generation

### 3.2 Experimental Parameters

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
