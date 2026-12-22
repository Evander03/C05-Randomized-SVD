# C05 - Randomized SVD and Power Iteration

## Project Title

**Can 15 Random Directions Approximate the Top 10 Components?**

A study of Randomized Singular Value Decomposition (Randomized SVD) and Power Iteration.

## Project Overview

This project investigates whether a small number of random projections can accurately approximate the top singular components of a matrix.

We compare:

- Exact Truncated SVD
- Randomized SVD
- Randomized SVD with Power Iteration

## Experimental Setup

| Parameter | Value |
|---|---:|
| Target rank (k) | 10 |
| Oversampling dimension (l) | 15 |
| Power iteration (q) | 0, 1, 2, 3, 5 |

We will test matrices with different singular value distributions:

1. Fast decay
2. Slow decay
3. Clear spectral gap

## Evaluation Metrics

We evaluate the algorithms using three main metrics:

1. **Relative Frobenius Error:** Measures the approximation accuracy of the computed low-rank matrix.
2. **Error Ratio Compared with Optimal Truncated SVD:** Measures how close Randomized SVD is to the optimal rank-k approximation.
3. **Execution Time:** Measures the computational time required by each algorithm.

Memory usage and detailed matrix multiplication costs are not directly measured in the current experiments and are left for future work.

## Project Structure

- `src/`: Core algorithm implementations
- `experiments/`: Experimental scripts and configurations
- `results/`: Experimental data and figures
- `docs/`: Checkpoints, paper, and presentation
- `tests/`: Algorithm tests

## Team

- Member A: Randomized SVD, matrix generation, accuracy experiments
- Member B: Exact SVD, Power Iteration, performance experiments

## Environment

Python 3.10+

## Project Status

In progress.
