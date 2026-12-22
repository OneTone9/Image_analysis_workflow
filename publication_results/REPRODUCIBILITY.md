# Glacies revision: verified three-site spatial analysis

## Frozen analysis snapshot
- Analysis source commit: 1b4d4ab3a637372d792b76e498cead94609bf9ec
- Actions run: https://github.com/OneTone9/Image_analysis_workflow/actions/runs/50834924965 (success, 21 December 2026).
- Artifact: https://github.com/OneTone9/Image_analysis_workflow/actions/runs/50834924965/artifacts/17452027162
- Artifact ZIP SHA-256: a8c5e0d47e35dae7be64e62575fcb048bbd9198d27e834f3a7a05c0d7428f7a9
- CSVs in this directory are exact copies from the artifact. The original output includes detection checks, area histograms, KDE maps and the combined Ripley plot. Actions artifacts may expire; the CSVs here remain versioned and figures can be regenerated.

## Reproduce
From the repository root, using Python 3.11 (CI used 3.11.18):
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r publication_results/requirements-analysis.txt
python all_sites_analysis.py
```
On Windows activate with `.venv\\Scripts\\activate`. The inputs are the three manually annotated JPEGs in `Data samples/`, not unannotated scans. Inspect `results/<site>/detection_check.png`. Compare the numerical outputs with the archived CSVs (allow small floating-point differences). This snapshot was independently checked by recomputing the descriptive statistics, nearest-neighbour distances, all 20 Ripley radii, 999 CSR simulations and global p-values from the artifact feature coordinates and areas.

## Interpretation and limitations
Each circular plot has nominal area π × 3² = 28.27 m². Components are included by centroid; area is the entire included component, not a clipped border area. KDE is descriptive and uncorrected; intensity has units features/m². Ripley L uses translation correction and conditional uniform simulations (n fixed, seed 20261221, 999 draws, radii 0.05–1.00 m). Pointwise 95% envelopes are not simultaneous. The separate global p-value compares mean squared departure from L(r)=r over the radius grid. It is an exploratory within-plot test, not a test of replicated site effects. Finite feature extent, annotation subjectivity, scale distortion and non-overlap can affect apparent pattern. The slope is not included in point-pattern inference.

The raw meteorological time series, snow-pit logs, column sampling sheets and paired ruler measurements are not included; only reported manuscript summaries are available for those quantities. Do not treat reconstructed summaries as raw observations. No license has been selected or modified.
