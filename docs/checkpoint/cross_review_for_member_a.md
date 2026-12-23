# Code, Data, Figure & Cross-Review Checklist (Member B -> Member A)

- **Reviewer:** Wang Wenjie (Member B, `@Antler-wwj`)
- **Reviewed Baseline:** `0f41c38` (`main`)
- **Last Updated:** 2026-12-22
- **Scope:**
  1. **Member B Responsibility Audit:** `src/exact_svd.py`, `src/power_iteration.py`, `experiments/run_experiments.py`, `experiments/plot_results.py`, `results/data/experiment_results.csv`, and `results/figures/*.png`.
  2. **Cross-Review of Member A's Part:** `src/randomized_svd.py`, `src/matrix_generator.py`, `README.md`, and `docs/paper/paper.md` (Abstract, Sections 1–2, Section 6).
- **Principle:** Findings below preserve Member A's code and committed data untouched so both members can agree on final merges.

---

## 1. Summary Verdict

- **Core numerical correctness: PASS.** All 4 modules in `src/` produce mathematically sound outputs on the experimental configurations; all 162 rows in `results/data/experiment_results.csv` are complete, consistent, and numerically reproducible (`< 6.67e-16` under default OpenBLAS threads; see `docs/checkpoint/reproduction_report.md`).
- **Regression test coverage added:** 6 `pytest` suites added under `tests/` (`test_matrix_generator.py`, `test_exact_svd.py`, `test_power_iteration.py`, `test_randomized_svd.py`, `test_experiment_pipeline.py`, `test_subspace_analysis.py`).
- **Highest-priority coordination item for Member A:** See **Item A7** below — updating `paper.md` **Abstract** and **Section 6 Conclusion** so they reflect our Section 4.5 subspace-recovery finding (`R_F = 1.0064` yet $\theta_{\max}^{(U)} = 82.40^\circ$).

---

## 2. Audit of Member B's Scope (Exact SVD, Power Iteration, Experiment Scripts, Data & Figures)

### 2.1 `src/exact_svd.py` & `src/power_iteration.py`
| # | File & Lines | Observation | Status | Recommendation |
| :--- | :--- | :--- | :--- | :--- |
| B1 | `src/exact_svd.py:38` | Calls `np.linalg.svd(A, full_matrices=False)` (LAPACK `_gesdd` full economy SVD) then truncates `[:k]`. | **Resolved in paper Sec. 3.3 & 5** | Keep baseline; clarify dense SVD-then-truncate scope in defense. |
| B2 | `src/exact_svd.py:48-51` | Divides by `np.linalg.norm(A, ord="fro")` without zero-norm guard (all-zero input returns `NaN`). | **Open (low risk)** | Document non-zero real 2D matrix scope or add guard if agreed. |
| B3 | `src/exact_svd.py:40-42` | `U_k`, `Vt_k` return NumPy views referencing full factor arrays. | **Noted** | No impact on accuracy/runtime; relevant only if measuring memory. |
| B4 | `src/power_iteration.py` | Verified numerically equivalent to the loop in `randomized_svd.py` on the configurations covered by regression tests, but currently unused by `randomized_svd.py`. Default `n_iter=2` differs from RSVD default `0`. | **Pending Member A decision (see A1)** | Decide whether to refactor or keep frozen. |

### 2.2 `experiments/run_experiments.py` & `experiments/experiment_config.py`
| # | File & Lines | Observation | Status | Recommendation |
| :--- | :--- | :--- | :--- | :--- |
| B5 | `experiments/run_experiments.py:49-55, 99-105` | `generate_matrix(..., seed=42)` and first randomized trial (loop index `0`, recorded as `repeat = 1`) reuse `seed = 42`, overlapping the first $n\ell$ Gaussian draws (`1,500` / `4,500` / `12,000`). | **Disclosed in paper Sec. 4.5 & 5 + sensitivity verified** | Keep historical CSV frozen; note independent `SeedSequence.spawn` for future work. |
| B6 | `experiments/run_experiments.py:129-135` | Hardcodes output to `results/data/experiment_results.csv`, overwriting committed results on every run. | **Open (mitigated in tests/repro)** | Optional `--output` flag later. |
| B7 | `experiments/run_experiments.py:4` & `experiment_config.py:6` | Unused `import time` and unused constant `L = K + OVERSAMPLING`. | **Open (optional hygiene)** | Clean up if editing scripts. |

### 2.3 Visual Inspection of `results/figures/relative_error.png` & `results/figures/running_time.png`
| # | Figure / Script | Observation | Status | Recommendation |
| :--- | :--- | :--- | :--- | :--- |
| B8 | `running_time.png` (`plot_results.py:67-107`) | Linear y-axis (~0.90 s) compresses all RSVD curves and `200×100` Exact SVD flat against `0.0`. | **Addressed for PPT via custom log-ms visuals** | Keep original PNGs intact; use dedicated log-ms charts in slides. |
| B9 | Both figures (`plot_results.py:48-53, 91-96`) | All three Exact SVD dashed lines share identical light-blue color; legend sorted alphabetically (`1000x800, 200x100, 500x300`). | **Open (original preserved)** | Keep paper figures intact unless both agree to regenerate. |
| B10 | `plot_results.py` | Top-level script execution on import (no `if __name__ == "__main__":`). | **Open (optional hygiene)** | Wrap in `main()` if refactored. |
| B11 | Figures vs. Paper text | Figures plot 3-repeat means while prose ranges report individual-run min–max. | **Resolved in paper captions & tables** | Statistical conventions now stated explicitly. |

---

## 3. Cross-Review Checklist for Member A (Algorithm Implementation, README & Paper Sections 1–2, 6)

| # | Location | Observation | Status | Suggested Action (For Member A) |
| :--- | :--- | :--- | :--- | :--- |
| **A7 (HIGH)** | `paper.md` Abstract (`:17-23`) & Sec. 6 Conclusion (`:520-530`) | Current Abstract and Section 6 give an unconditional positive answer ("yes, 15 random directions accurately approximate the top 10 components"), which does not yet incorporate Member B's Section 4.5 finding (`R_F = 1.0064` yet $\theta_{\max}^{(U)} = 82.40^\circ$ on slow decay). | **Needs Member A edit** | Add one sentence to Abstract and refine Section 6 Conclusion to distinguish **near-optimal Frobenius reconstruction** (27/27 within 1% at $q \in \{2,3,5\}$) from **leading subspace recovery** (spectrum-dependent; up to `82.40°` on slow decay). |
| A1 | `src/randomized_svd.py:55-65` vs. `src/power_iteration.py` | `randomized_svd.py` duplicates the QR power-iteration loop instead of calling `power_iteration()`. Verified numerically equivalent on the configurations covered by regression tests. | **Pending decision** | Keep as-is to avoid late-stage churn, or refactor with regression suite passing. |
| A2 | `src/randomized_svd.py:39-46, 52-53, 83-86` | Zero matrix produces `NaN`; `k=True` passes range check; `float32` input promotes to `float64` via `standard_normal` (unlike `exact_svd.py`). | **Noted** | No impact on `float64` synthetic experiments; keep in mind for Q&A. |
| A3 | `src/matrix_generator.py:45-47` | `gap` spectrum hardcodes jump at index `10` (fixed for `K = 10`). | **Noted** | Documented as rank-10 study generator. |
| A4 | `paper.md` Sec. 2.1–2.3 (`:157-169`) & `README.md:24` | ① Sec. 2.3 reuses exact $U, \Sigma, V, A_k$ for randomized factors instead of $\widehat{U}_k, \widetilde{\Sigma}_k, \widetilde{V}_k, \widehat{A}_k$. ② `README.md:24` calls `l = 15` "Oversampling dimension (l)" instead of "Oversampling parameter $p=5$, sampling dimension $\ell = k + p = 15$". | **Sec. 3–5 unified; Sec. 2 & README pending** | Align symbols ($R_F, E_{\mathrm{opt}}, \widehat{A}_k, \ell$) across Sec. 2 and `README.md`. |
| A5 | `paper.md` Sec. 2.4 | Spectral identity $(AA^T)^q A \Omega = U \Sigma^{2q+1} V^T \Omega$ was added in Sec. 4.3. | **Added in Sec. 4.3** | Optional: introduce earlier in Sec. 2.4 and cross-reference in Sec. 4.3. |
| A6 | `paper.md` Sec. 2 (`:49-202`) | Sec. 2 still uses `\(...\)` / `\[...\]` while Sec. 3–5 now use GitHub-compatible `$...$` / `$$...$$`. | **Sec. 3–5 fixed; Sec. 2 pending** | Convert Sec. 2 delimiters to `$...$` / `$$...$$` for clean GitHub rendering. |
