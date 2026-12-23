"""Analyze the three manually annotated circular rain-on-snow survey plots.

The default settings reproduce the verified publication results. Image coordinates
have positive y downward; feature inclusion is based on the centroid, not clipping.
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image, UnidentifiedImageError
from scipy import ndimage
from scipy.spatial.distance import pdist, squareform
from scipy.stats import gaussian_kde

ROOT = Path(__file__).resolve().parent
SITES = ("meadow", "field", "forest")
PLOT_RADIUS_M = 3.0
PLOT_AREA_M2 = np.pi * PLOT_RADIUS_M**2
RED_CHANNEL_MIN = 180
RED_OTHER_CHANNEL_MAX = 100
DARK_CHANNEL_MAX = 80
MORPHOLOGY_SIZE_PX = 3
MIN_COMPONENT_AREA_PX = 5
KDE_BANDWIDTH_FACTOR = 0.15
KDE_GRID_POINTS = 151
HISTOGRAM_BINS = 15
RIPLEY_RADII_M = np.arange(1, 21) * 0.05
CSR_SEED = 20261221
CSR_SIMULATIONS = 999
FIGURE_DPI = 600


def extract(path: Path) -> tuple[pd.DataFrame, np.ndarray, tuple[float, float, float]]:
    """Extract annotated components and convert their centroid and area to metric units."""
    try:
        with Image.open(path) as source:
            image = np.asarray(source.convert("RGB"))
    except (FileNotFoundError, UnidentifiedImageError, OSError) as exc:
        raise ValueError(f"Cannot read annotated image {path}: {exc}") from exc

    red_channel, green_channel, blue_channel = image.transpose(2, 0, 1)
    structure = np.ones((MORPHOLOGY_SIZE_PX, MORPHOLOGY_SIZE_PX), bool)
    red_mask = (
        (red_channel > RED_CHANNEL_MIN)
        & (green_channel < RED_OTHER_CHANNEL_MAX)
        & (blue_channel < RED_OTHER_CHANNEL_MAX)
    )
    red_mask = ndimage.binary_closing(
        ndimage.binary_opening(red_mask, structure=structure), structure=structure
    )
    red_y, red_x = np.nonzero(red_mask)
    if not len(red_x):
        raise ValueError(f"No red calibration circle found in {path}")
    center_x, center_y = red_x.mean(), red_y.mean()
    radius_px = np.median(np.hypot(red_x - center_x, red_y - center_y))
    if not np.isfinite(radius_px) or radius_px <= 0:
        raise ValueError(f"Invalid red calibration circle radius in {path}")
    scale_m_per_px = PLOT_RADIUS_M / radius_px

    dark_mask = ndimage.binary_opening(
        (red_channel < DARK_CHANNEL_MAX)
        & (green_channel < DARK_CHANNEL_MAX)
        & (blue_channel < DARK_CHANNEL_MAX)
        & ~red_mask,
        structure=structure,
    )
    labels, _ = ndimage.label(dark_mask)
    counts = np.bincount(labels.ravel())[1:]
    component_ids = np.flatnonzero(counts >= MIN_COMPONENT_AREA_PX) + 1
    if not len(component_ids):
        raise ValueError(f"No annotated objects found in {path}")
    centroid_y, centroid_x = np.asarray(
        ndimage.center_of_mass(dark_mask, labels, component_ids)
    ).T
    # Retain entire components whose centroids lie within the circular window.
    keep = np.hypot(centroid_x - center_x, centroid_y - center_y) <= radius_px
    features = pd.DataFrame(
        dict(
            centroid_x_px=centroid_x[keep],
            centroid_y_px=centroid_y[keep],
            centroid_x_m=(centroid_x[keep] - center_x) * scale_m_per_px,
            centroid_y_m=(centroid_y[keep] - center_y) * scale_m_per_px,
            area_px=counts[component_ids - 1][keep],
        )
    )
    features["area_cm2"] = features.area_px * scale_m_per_px**2 * 1e4
    features.insert(0, "object_id", np.arange(1, len(features) + 1))
    return features, image, (center_x, center_y, radius_px)


def ripley(points: np.ndarray, corrected: bool = True) -> np.ndarray:
    """Return Ripley's L(r), with circular translation correction by default."""
    n = len(points)
    if n < 2:
        raise ValueError("Ripley's L requires at least two points")
    distances = np.sort(pdist(points))
    pair_counts = np.searchsorted(distances, RIPLEY_RADII_M, side="right")
    if corrected:
        # Intersection area of two equal circles separated by distance q.
        q = distances[distances <= RIPLEY_RADII_M[-1]]
        overlap = (
            2 * PLOT_RADIUS_M**2 * np.arccos(q / (2 * PLOT_RADIUS_M))
            - 0.5 * q * np.sqrt(4 * PLOT_RADIUS_M**2 - q * q)
        )
        # Weight unordered pairs by A/overlap; factor 2 counts both directions.
        k = (
            2 * PLOT_AREA_M2
            * np.r_[0.0, np.cumsum(PLOT_AREA_M2 / overlap)][pair_counts]
            / (n * (n - 1))
        )
    else:
        # Historical notebook estimator (uncorrected, n*n normalization).
        k = 2 * PLOT_AREA_M2 * pair_counts / (n * n)
    return np.sqrt(k / np.pi)


def csr(points: np.ndarray) -> tuple[pd.DataFrame, float]:
    """Conditional uniform CSR simulations, pointwise envelope and global p-value."""
    rng = np.random.default_rng(CSR_SEED)
    n = len(points)
    observed = ripley(points)
    simulations = []
    for _ in range(CSR_SIMULATIONS):
        angle = rng.uniform(0, 2 * np.pi, n)
        radius = PLOT_RADIUS_M * np.sqrt(rng.random(n))
        simulations.append(ripley(np.c_[radius * np.cos(angle), radius * np.sin(angle)]))
    simulations = np.asarray(simulations)
    score = np.mean((observed - RIPLEY_RADII_M) ** 2)
    p_value = (
        1 + np.count_nonzero(np.mean((simulations - RIPLEY_RADII_M) ** 2, axis=1) >= score)
    ) / (CSR_SIMULATIONS + 1)
    table = pd.DataFrame(
        dict(
            radius_m=RIPLEY_RADII_M,
            observed_L_m=observed,
            historical_uncorrected_L_m=ripley(points, False),
            csr_theoretical_m=RIPLEY_RADII_M,
            csr_lower_pointwise_m=np.quantile(simulations, 0.025, axis=0),
            csr_upper_pointwise_m=np.quantile(simulations, 0.975, axis=0),
        )
    )
    return table, p_value


def save(fig, path: Path) -> None:
    """Save a publication-resolution PNG and release its figure resources."""
    fig.tight_layout()
    fig.savefig(path.with_suffix(".png"), dpi=FIGURE_DPI, bbox_inches="tight")
    plt.close(fig)


def analyze(site: str, input_dir: Path, output_dir: Path) -> tuple[dict, pd.DataFrame]:
    """Analyze one site and write its four tables and three diagnostic figures."""
    image_path = input_dir / f"{site}_3m_areas.jpg"
    features, image, (center_x, center_y, radius_px) = extract(image_path)
    points = features[["centroid_x_m", "centroid_y_m"]].to_numpy()
    areas = features.area_cm2.to_numpy()
    if len(points) < 3:
        raise ValueError(f"{site}: at least three annotated features inside the circle are required")
    distances = squareform(pdist(points))
    np.fill_diagonal(distances, np.inf)
    nearest = distances.min(axis=1)
    l_table, p_value = csr(points)
    summary = dict(
        site=site, n=len(areas), survey_area_m2=PLOT_AREA_M2,
        feature_density_m2=len(areas) / PLOT_AREA_M2,
        area_min_cm2=areas.min(), area_max_cm2=areas.max(),
        area_mean_cm2=areas.mean(), area_median_cm2=np.median(areas),
        area_sd_cm2=areas.std(ddof=1), total_area_cm2=areas.sum(),
        coverage_percent=areas.sum() / 1e4 / PLOT_AREA_M2 * 100,
        nn_mean_cm=nearest.mean() * 100, nn_sd_cm=nearest.std(ddof=1) * 100,
        csr_global_p=p_value,
    )

    # KDE intensity (features/m²), descriptive and not boundary corrected.
    grid = np.linspace(-PLOT_RADIUS_M, PLOT_RADIUS_M, KDE_GRID_POINTS)
    xx, yy = np.meshgrid(grid, grid)
    mask = xx**2 + yy**2 <= PLOT_RADIUS_M**2
    intensity = np.full(xx.shape, np.nan)
    try:
        intensity[mask] = gaussian_kde(points.T, bw_method=KDE_BANDWIDTH_FACTOR)(
            np.vstack([xx[mask], yy[mask]])
        ) * len(points)
    except (np.linalg.LinAlgError, ValueError) as exc:
        raise ValueError(f"{site}: KDE requires non-degenerate two-dimensional centroids") from exc

    out = output_dir / site
    out.mkdir(parents=True, exist_ok=True)
    features.to_csv(out / "features.csv", index=False)
    pd.DataFrame([summary]).to_csv(out / "summary.csv", index=False)
    pd.DataFrame(dict(nearest_neighbour_distance_m=nearest)).to_csv(
        out / "nearest_neighbour.csv", index=False
    )
    l_table.to_csv(out / "ripley_L.csv", index=False)

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.imshow(image)
    ax.scatter(features.centroid_x_px, features.centroid_y_px, s=7, c="red")
    ax.add_patch(plt.Circle((center_x, center_y), radius_px, fill=False, color="blue"))
    ax.axis("off")
    save(fig, out / "detection_check")

    fig, ax = plt.subplots(figsize=(5, 4))
    ax.hist(areas, bins=HISTOGRAM_BINS, edgecolor="black")
    ax.set(xlabel="Funnel area (cm²)", ylabel="Count", title=site.capitalize())
    save(fig, out / "area_histogram")

    fig, ax = plt.subplots(figsize=(5, 4.7))
    im = ax.pcolormesh(xx, yy, intensity, shading="auto", cmap="viridis")
    ax.scatter(*points.T, s=6, c="white", edgecolors="black", linewidths=0.2)
    ax.set(xlabel="Image x (m)", ylabel="Image y (m)", aspect="equal", title=site.capitalize())
    ax.invert_yaxis()
    fig.colorbar(im, ax=ax, label="Estimated intensity (features/m²)")
    save(fig, out / "kde_intensity")
    return summary, l_table


def main() -> None:
    """Run all three publication sites with optional input/output path overrides."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=ROOT / "Data samples")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    for site in SITES:
        image_path = args.input_dir / f"{site}_3m_areas.jpg"
        if not image_path.is_file():
            parser.error(f"Required image not found: {image_path}")

    rows = []
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
    for site, ax in zip(SITES, axes):
        summary, l_table = analyze(site, args.input_dir, args.output_dir)
        rows.append(summary)
        x = l_table.radius_m.to_numpy()
        ax.fill_between(
            x, l_table.csr_lower_pointwise_m.to_numpy(),
            l_table.csr_upper_pointwise_m.to_numpy(), alpha=0.25, label="95% pointwise CSR",
        )
        ax.plot(x, x, "k--", label="CSR")
        ax.plot(x, l_table.observed_L_m, label="Observed")
        ax.set(title=f"{site.capitalize()} (n={summary['n']})", xlabel="r (m)")
    axes[0].set_ylabel("L(r) (m)")
    axes[0].legend(fontsize=8)
    save(fig, args.output_dir / "ripley_L_all_sites")
    table = pd.DataFrame(rows)
    table.to_csv(args.output_dir / "site_comparison.csv", index=False)
    print("RESULTS_CSV_START")
    print(table.to_csv(index=False))
    print("RESULTS_CSV_END")


if __name__ == "__main__":
    main()
