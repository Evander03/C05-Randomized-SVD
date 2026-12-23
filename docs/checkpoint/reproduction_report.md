# Independent Experiment Reproduction Report (Member B)

- **Reviewer / Reproducer:** Wang Wenjie (Member B, `@Antler-wwj`)
- **Date:** 2026-12-22
- **Baseline Commit:** `0f41c38` (`Simplify experimental environment and limitations`)
- **Working Branch:** `member-b/experiment-review`
- **Original Data Integrity (SHA-256 verified untouched throughout):**
  - `results/data/experiment_results.csv`: `874df598cdc323afb53664a96e38b6a828aa293149766cc5b2033b389980ef5a`
  - `results/figures/relative_error.png`: `de3ef8575a265ed2eb1f25d1cdfb78166dfbcb5048433fc74d15c5fb9c219f7f`
  - `results/figures/running_time.png`: `eee7ea1d76de9dbbedb01b252a398686dce1fa3562dd95aa1565b819b59c17d4`

---

## 1. Reproduction Environment

| Item | Original Environment (Member A, per `paper.md`) | Independent Reproduction Environment (Member B) |
| :--- | :--- | :--- |
| Operating System | Windows 11 | Windows (OS build `10.0.26300`) |
| CPU | Intel Core i5-12450H (8C / 12T) | Intel64 Family 6 Model 186 (16 logical processors) |
| Python | 3.13.9 | 3.10.10 |
| NumPy / SciPy | NumPy (version unspecified) | NumPy `2.2.6` / SciPy `1.15.3` |
| Pandas / Matplotlib | Installed | Pandas `2.3.3` / Matplotlib `3.10.8` |
| BLAS Backend | Default BLAS configuration (unspecified) | OpenBLAS `0.3.29` (default 16 threads) |
| Full Pipeline Wall Time | — | `3.69 s` (all 162 runs + CSV export) |

---

## 2. Structural & Numerical Verification (162 Records)

Executing the unmodified `experiments/run_experiments.py` pipeline against an isolated temporary root directory reproduced all **162 experimental records** (3 spectra × 3 matrix shapes × [1 Exact SVD + 5 Randomized SVD settings] × 3 repeats) and successfully generated both `relative_error.png` and `running_time.png` via `experiments/plot_results.py`.

| Verification Check | Original CSV | Reproduced CSV | Status |
| :--- | :---: | :---: | :---: |
| Total rows | 162 | 162 | PASS |
| Missing values (`NaN`) | 0 | 0 | PASS |
| Duplicate configuration keys | 0 | 0 | PASS |
| Matched keys across both CSVs | 162 / 162 | 162 / 162 | PASS |
| Max abs diff in `optimal_error` | — | `0.0` | PASS |
| Max abs diff in `relative_error` | — | `≈ 2.22e-16` (`< 2.3e-16`) | PASS |
| Max abs diff in `error_ratio` | — | `≈ 6.66e-16` (`< 6.67e-16`) | PASS |
| Plotting pipeline (`plot_results.py`) | 2 PNGs | 2 PNGs generated cleanly | PASS |
| Original CSV & figures unmodified | Verified by SHA-256 | Verified by SHA-256 | PASS |

**Conclusion on Accuracy Reproducibility:**
Under Member B's default multi-threaded OpenBLAS configuration, all 162 accuracy records in `results/data/experiment_results.csv` are reproduced to floating-point precision (maximum observed absolute error-ratio difference approximately $6.66 \times 10^{-16}$, i.e., $< 6.67 \times 10^{-16}$; note that switching to single-threaded OpenBLAS yields $\approx 2.66 \times 10^{-15}$ due to summation order). This also confirms that the committed CSV matches the updated fast-decaying spectrum definition `np.exp(-np.arange(rank) / 5.0)` in `src/matrix_generator.py` (`optimal_error ≈ 0.135335283236613` for all three matrix shapes).

---

## 3. Runtime Comparison Across Machines

Because wall-clock runtime depends on CPU architecture, OS scheduling, Python/NumPy build, and BLAS thread pool behavior, runtimes are compared **within each machine** rather than mixing cross-machine absolute timings.

### 3.1 Uncontrolled Pipeline Timings (Default Multi-Thread BLAS, Pooled Across Spectra)

| Matrix Size | Algorithm ($n$ per size) | Original CSV (ms) min–max (median) | Member B Repro (ms) min–max (median) | Consistent Trend? |
| :--- | :--- | :---: | :---: | :---: |
| `200×100` | Exact SVD ($n=9$) | `16.01–43.80` (`19.74`) | `9.82–15.43` (`11.73`) | Yes (RSVD faster) |
| `200×100` | Randomized SVD ($n=45$) | `0.41–4.75` (`1.53`) | `0.25–1.13` (`0.48`) | Yes |
| `500×300` | Exact SVD ($n=9$) | `41.71–242.19` (`103.81`) | `29.38–45.03` (`32.50`) | Yes (RSVD faster) |
| `500×300` | Randomized SVD ($n=45$) | `1.84–26.41` (`6.26`) | `0.87–3.60` (`1.78`) | Yes |
| `1000×800` | Exact SVD ($n=9$) | `794.46–948.45` (`883.13`) | `177.93–220.98` (`201.72`) | Yes (RSVD faster) |
| `1000×800` | Randomized SVD ($n=45$) | `7.64–107.70` (`33.25`) | `3.06–23.09` (`6.97`) | Yes |

### 3.2 Archived Controlled Single-Thread BLAS Benchmark (`fast` Spectrum)

To inspect runtime scaling under controlled conditions with full archival reproducibility, we ran `experiments/benchmark_controlled.py` (`results/controlled/timing_raw.csv`, `timing_summary.csv`, `environment.json`): **1 OpenBLAS thread**, **2 warmups** per config, **10 formal rounds** with **randomized execution order** per round, fixed matrix `seed=42` and projection `seed=42`:

| Matrix Size | Algorithm | $q$ | Median (ms) | IQR (Q25–Q75, ms) | Median Speedup vs. Exact |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `200×100` | Exact SVD | — | `1.300` | `1.268–1.363` | `1.0×` |
| `200×100` | Randomized SVD | 0 | `0.198` | `0.187–0.265` | `6.6×` |
| `200×100` | Randomized SVD | 1 | `0.320` | `0.290–0.400` | `4.1×` |
| `200×100` | Randomized SVD | 2 | `0.402` | `0.390–0.450` | `3.2×` |
| `200×100` | Randomized SVD | 3 | `0.543` | `0.487–0.629` | `2.4×` |
| `200×100` | Randomized SVD | 5 | `0.731` | `0.677–0.844` | `1.8×` |
| `500×300` | Exact SVD | — | `13.222` | `13.067–13.893` | `1.0×` |
| `500×300` | Randomized SVD | 0 | `1.035` | `0.997–1.066` | `12.8×` |
| `500×300` | Randomized SVD | 1 | `1.376` | `1.315–1.461` | `9.6×` |
| `500×300` | Randomized SVD | 2 | `1.884` | `1.852–2.023` | `7.0×` |
| `500×300` | Randomized SVD | 3 | `2.275` | `2.200–2.369` | `5.8×` |
| `500×300` | Randomized SVD | 5 | `3.119` | `2.964–3.313` | `4.2×` |
| `1000×800` | Exact SVD | — | `175.490` | `174.457–176.583` | `1.0×` |
| `1000×800` | Randomized SVD | 0 | `4.215` | `4.151–4.376` | `41.6×` |
| `1000×800` | Randomized SVD | 1 | `6.233` | `6.120–6.327` | `28.2×` |
| `1000×800` | Randomized SVD | 2 | `8.181` | `8.064–8.308` | `21.5×` |
| `1000×800` | Randomized SVD | 3 | `10.267` | `10.023–10.484` | `17.1×` |
| `1000×800` | Randomized SVD | 5 | `14.306` | `14.109–15.055` | `12.3×` |

**Takeaway:** Under the controlled single-threaded benchmark on `fast`-decay matrices, **median runtime increased strictly monotonically and approximately linearly** with the tested values of $q$ across all three matrix sizes (on `1000×800 fast`, median speedup ranges from `12.3×` at $q=5$ to `41.6×` at $q=0$, with **`21.5×`** at $q=2$). These results are consistent with timing variability caused by system scheduling, warmup effects, and BLAS threading in the original 3-repeat multi-threaded CSV, although individual factor contributions were not isolated.

---

## 4. Issues Identified & Resolution Status

1. **Direct overwrite risk in scripts:** Running `experiments/run_experiments.py` or `experiments/plot_results.py` directly overwrites `results/data/experiment_results.csv` and `results/figures/*.png` in place. *(Mitigated in reproduction by redirecting `ROOT` to a temporary directory; logged in cross-review.)*
2. **Numerical discrepancies in draft documents vs. CSV:** All four prose summary range discrepancies and the truncation in `experiment_analysis.md` have been **fixed in Step 4/5** (`docs/paper/paper.md` Sections 3–5 and `docs/paper/experiment_analysis.md`).
3. **Random stream overlap in original setup:** The matrix generator and the first randomized trial (Python loop index `0`, recorded as `repeat = 1` in CSV) reuse `seed = 42`, resulting in an overlap of the first $n\ell$ standard normal draws (`1,500` for `200×100`, `4,500` for `500×300`, `12,000` for `1000×800`). Documented in `paper.md` Section 5; sensitivity check excluding `repeat = 1` confirmed the slow-decay subspace finding persists (max left principal angle `51.55 deg` at `1000×800, q=2, seed=44`).
