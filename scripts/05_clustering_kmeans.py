"""Script 05: K-means clustering on SVD embeddings.

Loads station embeddings (Z_svd.npy), evaluates KMeans for k in [2..10],
selects an optimal k using silhouette (or elbow fallback), and saves metrics
and final labels.

Execute from project root:
    python scripts/05_clustering_kmeans.py
"""
import sys
import pathlib

project_root = pathlib.Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

from src.utils.paths import mkdir_p
from src.utils.logging import get_logger
from src.models.clustering import evaluate_k_range, run_kmeans, compute_silhouette
from src.graph.graph_viz import get_map_bounds

logger = get_logger('scripts.05_clustering_kmeans')


def plot_metrics(metrics_df: pd.DataFrame, figs_dir: str):
    """Plot inertia and silhouette curves."""
    elbow_path = os.path.join(figs_dir, '50_kmeans_elbow.png')
    sil_path = os.path.join(figs_dir, '51_kmeans_silhouette.png')

    # Elbow plot (inertia)
    plt.figure(figsize=(7, 5), facecolor='white')
    plt.plot(metrics_df['k'], metrics_df['inertia'], marker='o', color='steelblue')
    plt.xlabel('k')
    plt.ylabel('Inertia (WCSS)')
    plt.title('K-means Elbow (inertia vs k)')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    os.makedirs(figs_dir, exist_ok=True)
    plt.savefig(elbow_path, dpi=150, facecolor='white')
    plt.close()
    logger.info(f"Saved elbow plot to {elbow_path}")

    # Silhouette plot
    plt.figure(figsize=(7, 5), facecolor='white')
    plt.plot(metrics_df['k'], metrics_df['silhouette'], marker='o', color='darkgreen')
    plt.xlabel('k')
    plt.ylabel('Silhouette score')
    plt.title('K-means silhouette vs k')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(sil_path, dpi=150, facecolor='white')
    plt.close()
    logger.info(f"Saved silhouette plot to {sil_path}")


def plot_clusters_map(stations: pd.DataFrame, labels: np.ndarray, outpath: str):
    """Plot stations on a lat/lon map colored by cluster."""
    logger.info(f"Plotting clusters map to {outpath}...")

    # Merge labels into stations (by index column)
    stations_plot = stations.copy()
    stations_plot['cluster'] = labels

    # Keep only stations with valid coordinates
    stations_plot = stations_plot.dropna(subset=['latitude', 'longitude'])
    n_points = len(stations_plot)
    logger.info(f"  Stations with coords: {n_points}")

    if n_points == 0:
        logger.warning("No stations with coordinates to plot")
        return

    # Compute map bounds
    lon_min, lon_max, lat_min, lat_max = get_map_bounds(stations_plot, margin=0.02)

    # Colors
    n_clusters = int(stations_plot['cluster'].nunique())
    base_cmap = plt.get_cmap('tab20')
    colors = base_cmap(np.linspace(0, 1, max(n_clusters, 3)))
    cmap = ListedColormap(colors)

    fig, ax = plt.subplots(figsize=(12, 10), facecolor='white')
    ax.set_facecolor('white')

    scatter = ax.scatter(
        stations_plot['longitude'],
        stations_plot['latitude'],
        c=stations_plot['cluster'],
        cmap=cmap,
        s=25,
        alpha=0.85,
        edgecolors='black',
        linewidths=0.3,
        zorder=2
    )

    # Legend
    handles, _ = scatter.legend_elements(num=n_clusters)
    ax.legend(handles, [f"Cluster {i}" for i in range(n_clusters)], title="Clusters", loc='upper right')

    ax.set_xlim(lon_min, lon_max)
    ax.set_ylim(lat_min, lat_max)
    ax.set_xlabel('Longitude', fontsize=11)
    ax.set_ylabel('Latitude', fontsize=11)
    ax.set_title(
        f"Clusters K-means sur la carte (k={n_clusters})\nStations colorées par cluster",
        fontsize=13,
        fontweight='bold'
    )
    ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
    ax.set_aspect('equal', adjustable='datalim')

    plt.tight_layout()
    os.makedirs(os.path.dirname(outpath), exist_ok=True)
    plt.savefig(outpath, dpi=150, facecolor='white')
    plt.close()

    logger.info(f"  Saved to {outpath}")


def choose_k(metrics_df: pd.DataFrame) -> int:
    """Choose k using silhouette (primary) or elbow (fallback)."""
    # Primary: max silhouette
    sil_series = metrics_df['silhouette']
    if sil_series.notna().any():
        k_sil = int(metrics_df.loc[sil_series.idxmax(), 'k'])
        logger.info(f"Silhouette-based choice: k={k_sil} (score={sil_series.max():.4f})")
        return k_sil

    # Fallback: elbow via largest relative inertia drop
    inertia = metrics_df['inertia'].values
    k_values = metrics_df['k'].values
    # Relative drop between successive k
    rel_drop = []
    for i in range(1, len(inertia)):
        drop = (inertia[i - 1] - inertia[i]) / max(inertia[i - 1], 1e-9)
        rel_drop.append(drop)
    if len(rel_drop) == 0:
        return int(k_values[0])
    elbow_idx = int(np.argmax(rel_drop)) + 1  # +1 because drop starts at k[1]
    k_elbow = int(k_values[elbow_idx])
    logger.info(f"Elbow fallback choice: k={k_elbow} (largest relative inertia drop)")
    return k_elbow


def main():
    outputs_dir = 'outputs'
    reports_dir = 'reports'
    figs_dir = 'figs'

    stations_path = os.path.join(outputs_dir, 'stations_enriched.csv')

    mkdir_p(outputs_dir)
    mkdir_p(reports_dir)
    mkdir_p(figs_dir)

    logger.info("=" * 80)
    logger.info("Script 05: K-means clustering on SVD embedding")
    logger.info("=" * 80)

    # Load embedding
    Z_path = os.path.join(outputs_dir, 'Z_svd.npy')
    if not os.path.exists(Z_path):
        logger.error(f"Embedding not found: {Z_path}")
        logger.error("Run scripts/04_dimensionality_reduction.py first")
        return

    Z = np.load(Z_path)
    n_samples, n_features = Z.shape
    logger.info(f"Loaded embedding: {Z.shape} (n_samples={n_samples}, n_features={n_features})")

    # Evaluate k range
    k_values = list(range(2, 11))  # 2..10
    logger.info(f"Evaluating k in {k_values}")
    metrics_df = evaluate_k_range(Z, k_values, random_state=42)

    # Save metrics
    metrics_csv = os.path.join(reports_dir, '05_kmeans_metrics.csv')
    metrics_df.to_csv(metrics_csv, index=False)
    logger.info(f"Saved metrics to {metrics_csv}")

    # Plot metrics
    plot_metrics(metrics_df, figs_dir)

    # Choose k
    k_final = choose_k(metrics_df)
    logger.info(f"\n✓ Final k selected: {k_final}")

    # Fit final model
    logger.info(f"Running final KMeans with k={k_final}...")
    labels, inertia = run_kmeans(Z, k=k_final, random_state=42)
    sil_final = compute_silhouette(Z, labels)
    logger.info(f"  Final inertia={inertia:.2f}, silhouette={sil_final:.4f}")

    # Save labels
    labels_path = os.path.join(outputs_dir, 'kmeans_labels.csv')
    labels_df = pd.DataFrame({
        'index': np.arange(len(labels), dtype=int),
        'cluster': labels.astype(int)
    })
    labels_df.to_csv(labels_path, index=False)
    logger.info(f"Saved labels to {labels_path}")

    # Plot clusters on map
    if os.path.exists(stations_path):
        stations = pd.read_csv(stations_path)
        logger.info("\nPlotting clusters on geographic map...")
        clusters_map_path = os.path.join(figs_dir, '52_kmeans_clusters_map.png')
        plot_clusters_map(stations, labels, clusters_map_path)
    else:
        logger.warning(f"Stations file not found for map plot: {stations_path}")

    # Summary
    logger.info("\n" + "=" * 80)
    logger.info("Summary")
    logger.info("=" * 80)
    logger.info(f"Embedding: {Z.shape}")
    logger.info(f"Tested k: {k_values}")
    logger.info(f"Selected k: {k_final}")
    logger.info(f"Final inertia: {inertia:.2f}")
    logger.info(f"Final silhouette: {sil_final:.4f}")
    logger.info(f"Outputs:")
    logger.info(f"  - Metrics CSV: {metrics_csv}")
    logger.info(f"  - Elbow plot: {os.path.join(figs_dir, '50_kmeans_elbow.png')}")
    logger.info(f"  - Silhouette plot: {os.path.join(figs_dir, '51_kmeans_silhouette.png')}")
    logger.info(f"  - Labels: {labels_path}")
    if os.path.exists(stations_path):
        logger.info(f"  - Clusters map: {os.path.join(figs_dir, '52_kmeans_clusters_map.png')}")
    logger.info("=" * 80)


if __name__ == '__main__':
    main()
