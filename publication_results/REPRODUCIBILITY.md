# Glacies revision: verified three-site spatial analysis

## Frozen analysis snapshot
- Analysis source commit: 1b4d4ab3a637372d792b76e498cead94609bf9ec
- Actions run: https://github.com/OneTone9/Image_analysis_workflow/actions/runs/50834924965 (success, 21 December 2026).
- Artifact: https://github.com/OneTone9/Image_analysis_workflow/actions/runs/50834924965/artifacts/17452027162
- Artifact ZIP SHA-256: a8c5e0d47e35dae7be64e62575fcb048bbd9198d27e834f3a7a05c0d7428f7a9
- CSVs in this directory are exact copies from the artifact. The original output includes detection checks, area histograms, KDE maps and the combined Ripley plot. Actions artifacts may expire; the CSVs here remain versioned and figures can be regenerated.

## Subsequent verification
- Actions run [51084150433](https://github.com/OneTone9/Image_analysis_workflow/actions/runs/51084150433), on commit `e15dd087f189aa5b489efa4484facb3ec1c70e34` (22 December 2026), completed successfully.
- Artifact [17558705371](https://github.com/OneTone9/Image_analysis_workflow/actions/runs/51084150433/artifacts/17558705371), ZIP SHA-256 `c723ab90fe6c231d25f07460648a0aa4110dee16374d069431df6717ee79f950`.
- All 13 CSV files matched the original archived numerical values. Twelve CSVs and all ten PNGs matched byte for byte; the field Ripley L CSV differed only in numeric text serialization. Parsed numeric values were identical.

## Reproduce
From the repository root, using Python 3.11 (CI used 3.11.18):
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r publication_results/requirements-analysis.txt
python all_sites_analysis.py
python tests/check_publication_results.py
```
On Windows activate with `.venv\\Scripts\\activate`. The inputs are the three manually annotated JPEGs in `Data samples/`, not unannotated scans. Inspect `results/<site>/detection_check.png`. Compare the numerical outputs with the archived CSVs (allow small floating-point differences). This snapshot was independently checked by recomputing the descriptive statistics, nearest-neighbour distances, all 20 Ripley radii, 999 CSR simulations and global p-values from the artifact feature coordinates and areas.

## Interpretation and limitations
Each circular plot has nominal area π × 3² = 28.27 m². Components are included by centroid; area is the entire included component, not a clipped border area. KDE is descriptive and uncorrected; intensity has units features/m². Ripley L uses translation correction and conditional uniform simulations (n fixed, seed 20261221, 999 draws, radii 0.05–1.00 m). Pointwise 95% envelopes are not simultaneous. The separate global p-value compares mean squared departure from L(r)=r over the radius grid. It is an exploratory within-plot test, not a test of replicated site effects. Finite feature extent, annotation subjectivity, scale distortion and non-overlap can affect apparent pattern. The slope is not included in point-pattern inference.

Recovered meteorological observations and four snow-pit profiles (23 December 2024) are archived separately in [`../observational_data/`](../observational_data/). See the data README for source reconciliation, corrections, gaps, and limitations; the original Pushkino snow-depth series, individual column sampling records and paired ruler measurements are not included. Do not treat reported manuscript summaries as raw observations. The analysis and data snapshot is unchanged. Current licensing is documented in [LICENSE](../LICENSE) and [LICENSE-DATA.md](../LICENSE-DATA.md); third-party RP5 records are excluded from those licenses.


## Publication release maintenance

The v1.0.0 code-quality update preserves all processing settings, estimators,
random seeds, output columns and figure styles. The script now exposes optional
input and output paths, named constants, clearer errors and function descriptions.
The automated check compares every generated CSV against this frozen snapshot
using relative tolerance 1e-10 and absolute tolerance 1e-12 and checks that all
ten PNG figures are readable. The CI workflow runs the analysis and regression
check on main and on pull requests into main. No archived result was replaced.

Local release verification on 23 December 2026 used Python 3.12.16,
NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, Matplotlib 3.10.8 and Pillow
13.0.0. With the same exact GitHub image inputs, all 13 CSVs and ten PNGs
were byte-for-byte identical before and after the code-quality update.
All 13 CSVs also matched the frozen publication CSVs within the regression
tolerances. The archived Python 3.11 CI dependency specification is retained.
