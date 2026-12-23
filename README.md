# Meadow example calculations: percolation-feature analysis

This is an example package for the image analysis used in the percolation-column manuscript.

## Files

- `meadow_example_calculations.ipynb` - Jupyter Notebook with the meadow-only analysis.
- `requirements.txt` - Python packages needed to run the notebook.

## Input image

Place the manually annotated meadow image in the same folder as the notebook and name it exactly:

```text
meadow_3m_areas.jpg
```

The image should contain:

1. a red circular boundary representing the 3 m radius analysis area;
2. black/dark manually annotated percolation features.

## Output folder

The notebook creates the output folder automatically:

```text
meadow_example_calculations/
```

All tables and figures are saved there.

## Outputs

The notebook saves:

```text
meadow_detected_features.csv
meadow_summary_statistics.csv
meadow_nearest_neighbour_distances.csv
meadow_ripley_l_function.csv
01_detected_black_objects_inside_red_circle.png
02_kde_density_map.png
03_area_distribution.png
04_ripley_l_function.png
```

## Plot style

The figure style follows the original analysis notebook:

- original image with a blue detected circle and red object centroids;
- KDE density map using the `viridis` colour map and red points;
- histogram with black bin edges and grid lines;
- Ripley's L-function with blue observed curve, black dashed CSR expectation, and a grey reference band.

## How to run

1. Open `meadow_example_calculations.ipynb`.
2. Place `meadow_3m_areas.jpg` in the same folder.
3. Run all cells.
4. Check the generated `meadow_example_calculations/` folder.


## Three-site analysis (Glacies revision)

The original meadow notebook remains unchanged. From the repository directory, run:

```bash
python -m pip install -r requirements.txt
python all_sites_analysis.py
```

This processes the three annotated JPEGs in `Data samples/` using the original RGB thresholds, 3 x 3 red-mask opening and closing, dark-mask opening, five-pixel minimum component size, and centroid inclusion within a nominal 3 m radius. The script exports feature coordinates and areas, descriptive summaries, nearest-neighbour distances, KDE figures, and Ripley's L curves to `results/`. The KDE is a descriptive, uncorrected intensity estimate using a Gaussian bandwidth factor of 0.15. Image coordinates retain positive y downward. Review the detection-check images before using the statistics.

The new L estimator uses translation edge correction for a circular window and n(n-1) normalization. It compares the observations with 999 uniform simulations conditioned on the number of mapped features, using seed 20261221 and radii 0.05–1.00 m at 0.05 m increments. The 95% pointwise envelope is not a simultaneous significance band; the separate global Monte Carlo p-value uses the mean squared deviation from L(r)=r over the entire radius grid. The historical uncorrected curve is also exported. These are exploratory within-plot analyses, not tests of causal site differences. The slope is excluded because its features are linear rather than discrete funnels.

This repository contains the annotated images, spatial-analysis code, and recovered meteorological observations and snow-pit records in [`observational_data/`](observational_data/). See the [data documentation](observational_data/README.md) for source provenance, author-approved corrections and limitations. The individual percolation-column mass/volume records and original Pushkino snow-depth series are not included. The verified publication snapshot is in [`publication_results/`](publication_results/), with full provenance and reproduction instructions in [`publication_results/REPRODUCIBILITY.md`](publication_results/REPRODUCIBILITY.md). The original meadow example is historical; use `all_sites_analysis.py` and the verified three-site snapshot for the revised manuscript.

## Licensing

The Python code and notebooks are licensed under the [MIT License](LICENSE). Original research materials and scientific documentation are licensed under [CC BY 4.0](LICENSE-DATA.md), where the rights holder has the right to license them. Third-party RP5 meteorological observations are excluded from both licenses and remain subject to the source's terms and conditions. See the [observational data documentation](observational_data/README.md).
