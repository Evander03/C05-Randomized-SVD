# C05 - Randomized SVD and Power Iteration

## Project Title

**Can 15 Random Directions Approximate the Top 10 Components?**

A study of Randomized Singular Value Decomposition (Randomized SVD), Power Iteration, and low-rank matrix approximation.

## 1. Project Overview

This project investigates whether a small number of random projections can accurately approximate the leading singular components of a matrix.

The study compares Randomized SVD with exact truncated SVD and examines how power iteration improves approximation accuracy.

The project consists of two experimental parts:

- **Course Fixed Main Experiment:** Uses the teacher-provided matrix and follows the required experimental protocol.
- **Extended Experiments:** Studies different singular value distributions and matrix sizes to investigate the general behavior and limitations of Randomized SVD.

## 2. Course Fixed Main Experiment

The main experiment uses the teacher-provided dataset `data.npz`.

### Experimental Setup

| Parameter | Value |
|---|---|
| Matrix shape | 180 × 240 |
| Data type | float32 |
| Target rank (k) | 10 |
| Oversampling | 5 |
| Sampling dimension (ℓ) | 15 |
| Power iterations (q) | 0, 1, 2, 3 |
| Random seeds | 17, 29, 43 |
| Number of randomized SVD runs | 12 |
| Dataset generation seed | 1701 |
| Singular value decay | j^(-0.65) |

### Algorithm Implementation

The randomized SVD implementation uses alternating matrix multiplications and QR orthogonalization:

1. Compute AᵀQ.
2. Apply QR decomposition.
3. Compute AZ.
4. Apply QR decomposition.

The implementation does not explicitly construct AAᵀ.

The main matrix multiplication count is:

| Power iteration q | Main matrix multiplications |
|---:|---:|
| 0 | 2 |
| 1 | 4 |
| 2 | 6 |
| 3 | 8 |

### Main Experiment Results

The experiment evaluates approximation accuracy against the optimal rank-k truncated SVD.

The results show that:

- At q = 0, randomized SVD has a noticeable approximation error gap.
- At q = 1, the error ratio becomes much closer to 1.
- At q = 2, the approximation is already very close to the optimal result.
- At q = 3, the error ratio approaches 1 even further.

These results demonstrate that power iteration substantially improves randomized low-rank approximation on the teacher-provided matrix.

### Main Experiment Outputs

The `output/` directory contains:

| File | Description |
|---|---|
| `results.csv` | Raw results from all 12 randomized SVD runs |
| `summary.csv` | Mean and standard deviation of the results for each q |
| `detail.csv` | Approximation error, orthogonality error, and matrix multiplication counts |
| `compare.png` | Comparison between randomized SVD and exact truncated SVD |
| `protocol.json` | Dataset metadata, experimental parameters, predictions, and software environment |

## 3. Extended Experiments

In addition to the course fixed experiment, we conduct extended experiments to investigate how Randomized SVD behaves under different matrix conditions.

### Experimental Setup

| Parameter | Value |
|---|---|
| Target rank (k) | 10 |
| Oversampling | 5 |
| Power iterations (q) | 0, 1, 2, 3, 5 |
| Singular value distributions | Fast decay, slow decay, spectral gap |
| Matrix shapes | 200 × 100, 500 × 300, 1000 × 800 |
| Repeats | 3 |
| Random seed | 42 |

The extended experiment contains 162 records, including exact SVD and randomized SVD results.

### Additional Analyses

- Approximation accuracy under different singular value distributions.
- Runtime comparisons under controlled single-thread execution.
- Principal subspace angle analysis.
- Comparison between Frobenius reconstruction error and subspace recovery accuracy.

An important observation is that a small Frobenius reconstruction error does not necessarily guarantee accurate recovery of the leading singular subspace.

## 4. Evaluation Metrics

The project uses the following metrics:

- **Relative Frobenius Error:** Measures the reconstruction error relative to the original matrix.
- **Error Ratio:** Compares randomized SVD error with the optimal rank-k truncated SVD error.
- **Orthogonality Error:** Measures the orthogonality of the computed left singular vectors.
- **Main Matrix Multiplication Count:** Measures the number of major matrix multiplications.
- **Execution Time:** Measures computational time, interpreted with consideration of hardware and system noise.
- **Principal Angles:** Measures the difference between computed and reference singular subspaces.

## 5. Project Structure

```text
C05-Randomized-SVD/
├── data.npz
├── src/
│   ├── exact_svd.py
│   ├── matrix_generator.py
│   ├── power_iteration.py
│   └── randomized_svd.py
├── experiments/
│   ├── main_experiment.py
│   ├── run_experiments.py
│   ├── benchmark_controlled.py
│   ├── analyze_subspace_angles.py
│   └── plot_results.py
├── output/
│   ├── results.csv
│   ├── summary.csv
│   ├── detail.csv
│   ├── compare.png
│   └── protocol.json
├── results/
│   ├── data/
│   ├── figures/
│   ├── controlled/
│   └── extended/
├── docs/
│   ├── checkpoint/
│   ├── paper/
│   └── slides/
├── tests/
├── requirements.txt
└── README.md
```

**Note:** `output/` stores the course fixed main experiment results, while `results/` stores the extended experiment data and analyses.

## 6. Reproducibility

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the course fixed main experiment:

```bash
python experiments/main_experiment.py
```

Run the extended experiments:

```bash
python experiments/run_experiments.py
```

The fixed main experiment uses the teacher-provided `data.npz` and records its dataset hash and software environment in `output/protocol.json`.

## 7. Team Contributions

The project is developed collaboratively by two members.

- **Member A:** Randomized SVD implementation, algorithm principles, experimental design, and paper development.
- **Member B:** Independent reproduction, exact SVD and power iteration verification, experimental analysis, and presentation development.

Both members participate in cross-review, result verification, and final integration.

## 8. Environment

The fixed main experiment was run with:

- Python 3.13.9
- NumPy 2.2.6
- Pandas 2.3.3
- Windows 11

## 9. Project Status

The course fixed main experiment and extended experimental analyses have been completed and archived.

The final paper, presentation, and project documentation are maintained in the `docs/` directory.
