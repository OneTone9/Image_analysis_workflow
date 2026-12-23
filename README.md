# Spatial analysis of rain-on-snow percolation features

Publication workflow accompanying the Glacies manuscript on percolation features
in a southern taiga snowpack. The main Python script analyses three manually
annotated circular plots (meadow, field and forest). The slope is described in
the manuscript but is not part of the point-pattern analysis.

## Quick start

From the repository root, using Python 3.11:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r publication_results/requirements-analysis.txt
python all_sites_analysis.py
python tests/check_publication_results.py
```

On Windows use `.venv\Scripts\activate` instead of
the source command. The installation uses the recorded publication dependency
versions; no notebook or interactive display is required.

## Repository contents

| Path | Purpose |
| --- | --- |
| `all_sites_analysis.py` | Main three-site analysis |
| `Data samples/` | Three annotated input JPEGs (3 m radius) |
| `publication_results/` | Frozen numerical outputs, dependency versions and reproducibility notes |
| `observational_data/` | Recovered meteorological observations and snow-pit datasets, with provenance |
| `tests/check_publication_results.py` | Regression check of all 13 CSVs and readability of ten figures |
| `meadow_example_calculations.ipynb` | Historical meadow-only example, not the publication workflow |

## Inputs, outputs and methods

The default inputs are `meadow_3m_areas.jpg`, `field_3m_areas.jpg` and
`forest_3m_areas.jpg` in `Data samples/`. Each image contains a red calibration
circle and dark manually annotated features. The script writes per-site feature
tables, summaries, nearest-neighbour distances, Ripley's L curves and three
diagnostic figures to `results/<site>/`. The combined site comparison and
Ripley figure are at the root of `results/`.

Optional paths (the defaults are relative to the script directory):

```bash
python all_sites_analysis.py --input-dir "Data samples" --output-dir results
python tests/check_publication_results.py --results results
```

The analysis uses the original RGB thresholds, 3 x 3 red-mask opening and closing, dark-mask opening, five-pixel minimum component size, and centroid inclusion within a nominal 3 m radius. The script exports feature coordinates and areas, descriptive summaries, nearest-neighbour distances, KDE figures, and Ripley's L curves to `results/`. The KDE is a descriptive, uncorrected intensity estimate using a Gaussian bandwidth factor of 0.15. Image coordinates retain positive y downward. Review the detection-check images before using the statistics.

The L estimator uses translation edge correction for a circular window and n(n-1) normalization. It compares the observations with 999 uniform simulations conditioned on the number of mapped features, using seed 20261221 and radii 0.05–1.00 m at 0.05 m increments. The 95% pointwise envelope is not a simultaneous significance band; the separate global Monte Carlo p-value uses the mean squared deviation from L(r)=r over the entire radius grid. The historical uncorrected curve is also exported. These are exploratory within-plot analyses, not tests of causal site differences. The slope is excluded because its features are linear rather than discrete funnels.

This repository contains the annotated images, spatial-analysis code, and recovered meteorological observations and snow-pit records in [`observational_data/`](observational_data/). See the [data documentation](observational_data/README.md) for source provenance, author-approved corrections and limitations. The individual percolation-column mass/volume records and original Pushkino snow-depth series are not included. The verified publication snapshot is in [`publication_results/`](publication_results/), with full provenance and reproduction instructions in [`publication_results/REPRODUCIBILITY.md`](publication_results/REPRODUCIBILITY.md).

## Historical meadow example

The original meadow-only notebook is retained for transparency and uses the
historical uncorrected Ripley estimator. To run it separately, install
`requirements.txt`, copy `Data samples/meadow_3m_areas.jpg` to the notebook's
working directory, and run all cells. Do not use its outputs in place of the
verified three-site publication results.

## Licensing

The Python code and notebooks are licensed under the [MIT License](LICENSE). Original research materials and scientific documentation are licensed under [CC BY 4.0](LICENSE-DATA.md), where the rights holder has the right to license them. Third-party RP5 meteorological observations are excluded from both licenses and remain subject to the source's terms and conditions. See the [observational data documentation](observational_data/README.md).
