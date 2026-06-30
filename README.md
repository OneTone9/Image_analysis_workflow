# Meadow example calculations: percolation-feature analysis

This is a minimal Zenodo-ready example package for the meadow-site image analysis used in the percolation-column manuscript.

## Files

- `meadow_example_calculations.ipynb` - Jupyter Notebook with the meadow-only analysis.
- `requirements.txt` - Python packages needed to run the notebook.
- `PUT_MEADOW_IMAGE_HERE.txt` - placeholder reminding where to put the input image.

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

