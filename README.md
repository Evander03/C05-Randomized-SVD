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

- Relative Frobenius error
- Approximation error compared with optimal truncated SVD
- Execution time
- Memory usage
- Matrix multiplication cost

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
