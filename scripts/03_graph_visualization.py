"""Script 03: Geographic visualization of connectivity graph.

Visualizes the top edges (by weight) on a geographic map using station coordinates.
Only edges above a specified quantile are shown to avoid clutter.

Execute from project root:
    python scripts/03_graph_visualization.py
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
from scipy import sparse

from src.utils.paths import mkdir_p
from src.utils.logging import get_logger
from src.graph.graph_viz import (
    build_edge_dataframe, get_map_bounds, normalize_weights
)
from src.graph.connectivity import compute_degrees

logger = get_logger('scripts.03_graph_visualization')


def plot_graph_geographic(
    stations: pd.DataFrame,
    edges_df: pd.DataFrame,
    outpath: str,
    quantile: float = 0.995
):
    """Plot geographic network graph with stations and edges.

    Args:
        stations: DataFrame with [index, latitude, longitude, station_name]
        edges_df: DataFrame with [i, j, weight, lat_i, lon_i, lat_j, lon_j, ...]
        outpath: Output file path
        quantile: Quantile used for edge filtering (for title)
    """
    logger.info(f"Plotting geographic graph to {outpath}...")

    # Filter stations with valid coordinates
    stations_valid = stations[stations['latitude'].notna() & stations['longitude'].notna()].copy()

    # Compute map bounds
    lon_min, lon_max, lat_min, lat_max = get_map_bounds(stations_valid, margin=0.02)

    # Create figure
    fig, ax = plt.subplots(figsize=(14, 10), facecolor='white')
    ax.set_facecolor('white')

    # Plot edges first (so they appear behind stations)
    if len(edges_df) > 0:
        logger.info(f"  Drawing {len(edges_df)} edges...")

        # Normalize edge weights for linewidth
        weights = edges_df['weight'].values
        linewidths = normalize_weights(weights, min_val=0.2, max_val=2.5)

        # Draw each edge as a line segment
        for idx, row in edges_df.iterrows():
            ax.plot(
                [row['lon_i'], row['lon_j']],
                [row['lat_i'], row['lat_j']],
                color='steelblue',
                alpha=0.15,
                linewidth=linewidths[idx],
                zorder=1
            )

    # Plot stations as scatter points
    logger.info(f"  Drawing {len(stations_valid)} stations...")
    ax.scatter(
        stations_valid['longitude'],
        stations_valid['latitude'],
        s=15,
        c='darkred',
        alpha=0.7,
        edgecolors='black',
        linewidths=0.3,
        zorder=2
    )

    # Set map bounds
    ax.set_xlim(lon_min, lon_max)
    ax.set_ylim(lat_min, lat_max)

    # Labels and title
    ax.set_xlabel('Longitude', fontsize=11)
    ax.set_ylabel('Latitude', fontsize=11)
    ax.set_title(
        f'Réseau de connectivité des stations (arêtes > quantile {quantile:.1%})\n'
        f'{len(stations_valid)} stations, {len(edges_df)} arêtes',
        fontsize=13,
        fontweight='bold'
    )

    # Grid
    ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)

    # Aspect ratio to preserve geographic scale
    ax.set_aspect('equal', adjustable='datalim')

    plt.tight_layout()
    
    # Save
    os.makedirs(os.path.dirname(outpath), exist_ok=True)
    plt.savefig(outpath, dpi=150, facecolor='white')
    plt.close()

    logger.info(f"  Saved to {outpath}")


def plot_submatrix_top_stations(
    A: sparse.csr_matrix,
    stations: pd.DataFrame,
    outpath: str,
    top_n: int = 100
):
    """Plot submatrix of top N most active stations sorted by degree.

    Args:
        A: CSR sparse connectivity matrix
        stations: DataFrame with station metadata
        outpath: Output file path
        top_n: Number of top stations to display
    """
    logger.info(f"Plotting submatrix of top {top_n} stations to {outpath}...")

    # Compute total degree (in + out)
    out_degree, in_degree = compute_degrees(A)
    total_degree = out_degree + in_degree

    # Get top N indices by total degree
    top_indices = np.argsort(-total_degree)[:top_n]
    logger.info(f"  Selected top {len(top_indices)} stations by degree")

    # Extract submatrix
    A_sub = A[top_indices, :][:, top_indices].toarray()
    logger.info(f"  Submatrix shape: {A_sub.shape}")

    # Get station names for labels
    stations_indexed = stations.set_index('index')
    station_names = []
    for idx in top_indices:
        try:
            name = stations_indexed.loc[idx, 'station_name']
            # Truncate long names
            if len(str(name)) > 30:
                name = str(name)[:27] + '...'
            station_names.append(str(name))
        except KeyError:
            station_names.append(f"Station {idx}")

    # Create figure
    fig, ax = plt.subplots(figsize=(16, 14), facecolor='white')

    # Use log scale for colormap (add 1 to avoid log(0))
    A_sub_log = np.log10(A_sub + 1)

    # Plot matrix
    im = ax.imshow(
        A_sub_log,
        cmap='YlOrRd',
        aspect='auto',
        interpolation='nearest',
        origin='upper'
    )

    # Colorbar
    cbar = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label('log10(nombre de trajets + 1)', fontsize=11)

    # Title
    ax.set_title(
        f'Sous-matrice de connectivité: Top {top_n} stations par degré total\n'
        f'(échelle logarithmique)',
        fontsize=14,
        fontweight='bold',
        pad=15
    )

    # Axis labels
    ax.set_xlabel('Station destination', fontsize=11)
    ax.set_ylabel('Station origine', fontsize=11)

    # Set ticks - show every 10th station to avoid clutter
    tick_positions = list(range(0, top_n, 10))
    ax.set_xticks(tick_positions)
    ax.set_yticks(tick_positions)
    ax.set_xticklabels([station_names[i] for i in tick_positions], rotation=90, fontsize=8)
    ax.set_yticklabels([station_names[i] for i in tick_positions], fontsize=8)

    # Grid
    ax.grid(False)

    plt.tight_layout()

    # Save
    os.makedirs(os.path.dirname(outpath), exist_ok=True)
    plt.savefig(outpath, dpi=150, facecolor='white', bbox_inches='tight')
    plt.close()

    logger.info(f"  Saved to {outpath}")

    # Log statistics
    nnz_sub = np.count_nonzero(A_sub)
    density = nnz_sub / (top_n * top_n)
    logger.info(f"  Submatrix stats: nnz={nnz_sub}, density={density:.3f}")


def main():
    outputs_dir = 'outputs'
    figs_dir = 'figs'
    mkdir_p(figs_dir)

    logger.info("=" * 80)
    logger.info("Script 03: Graph Geographic Visualization")
    logger.info("=" * 80)

    # Load connectivity matrix
    logger.info("Loading connectivity matrix...")
    A_path = os.path.join(outputs_dir, 'A_data.npz')
    if not os.path.exists(A_path):
        logger.error(f"Matrix not found: {A_path}")
        logger.error("Please run scripts/02_connectivity_analysis.py first")
        return

    A = sparse.load_npz(A_path)
    logger.info(f"  Loaded A: shape={A.shape}, nnz={A.nnz}")

    # Load enriched stations
    logger.info("Loading enriched stations...")
    stations_path = os.path.join(outputs_dir, 'stations_enriched.csv')
    if not os.path.exists(stations_path):
        logger.error(f"Stations not found: {stations_path}")
        logger.error("Please run scripts/02b_build_stations_enriched.py first")
        return

    stations = pd.read_csv(stations_path)
    logger.info(f"  Loaded stations: {len(stations)} rows")
    logger.info(f"  Valid coordinates: {stations['latitude'].notna().sum()}")

    # Filter edges by quantile
    quantile = 0.995
    logger.info(f"\nFiltering edges at quantile {quantile:.1%}...")
    edges_df = build_edge_dataframe(A, stations, quantile=quantile)

    if len(edges_df) == 0:
        logger.error("No edges after filtering. Try lowering the quantile.")
        return

    # Display top edges by weight
    logger.info("\nTop 10 edges by weight:")
    top_edges = edges_df.nlargest(10, 'weight')
    for idx, row in top_edges.iterrows():
        logger.info(
            f"  {row['station_name_i']:<40} → {row['station_name_j']:<40} : {row['weight']:.0f} trips"
        )

    # Plot
    logger.info("\nPlotting geographic graph...")
    outpath = os.path.join(figs_dir, '30_graph_geo_top_edges.png')
    plot_graph_geographic(stations, edges_df, outpath, quantile=quantile)

    # Plot submatrix of top stations
    logger.info("\nPlotting submatrix of top 100 stations...")
    outpath_sub = os.path.join(figs_dir, '32_A_submatrix_top100.png')
    plot_submatrix_top_stations(A, stations, outpath_sub, top_n=100)

    # Summary
    logger.info("\n" + "=" * 80)
    logger.info("Summary")
    logger.info("=" * 80)
    logger.info(f"Connectivity matrix: {A.shape[0]} stations, {A.nnz} edges total")
    logger.info(f"Filtered edges (>{quantile:.1%} quantile): {len(edges_df)}")
    logger.info(f"Stations with coordinates: {stations['latitude'].notna().sum()}")
    logger.info(f"\nOutputs:")
    logger.info(f"  - Geographic graph: {os.path.join(figs_dir, '30_graph_geo_top_edges.png')}")
    logger.info(f"  - Submatrix top 100: {os.path.join(figs_dir, '32_A_submatrix_top100.png')}")
    logger.info("=" * 80)


if __name__ == '__main__':
    main()
