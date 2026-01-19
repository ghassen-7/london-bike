"""Script 02: build station connectivity matrix A and basic diagnostics.

Minimal pipeline goal:
- Build `outputs/A_data.npz`
- Build `outputs/station_index_mapping.csv`
- Produce figures `figs/20_A_weight_distribution.png` and `figs/21_A_degree_distribution.png`

Execute from project root:
    python scripts/02_connectivity_analysis.py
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

from src.utils.config import DATA_PATHS
from src.utils.paths import mkdir_p
from src.utils.logging import get_logger
from src.data.loaders import load_journeys
from src.features.eda_features import clean_journeys
from src.graph.connectivity import (
    build_connectivity_matrix, compute_degrees
)

logger = get_logger('scripts.02_connectivity_analysis')

def plot_weight_distribution(A, figs_dir):
    """Plot histogram of edge weights (log scale)."""
    weights = A.data  # Get nonzero weights
    weights = weights[weights > 0]  # Ensure positive

    if len(weights) == 0:
        logger.warning("No nonzero weights to plot")
        return

    plt.figure(figsize=(10, 6))
    plt.hist(weights, bins=50, color='steelblue', alpha=0.7, edgecolor='black')
    plt.xlabel('Nombre de trajets (poids)')
    plt.ylabel('Fréquence')
    plt.title('Distribution des poids des arêtes (matrice A)')
    plt.yscale('log')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    outpath = os.path.join(figs_dir, '20_A_weight_distribution.png')
    plt.savefig(outpath, dpi=100)
    plt.close()
    logger.info(f"Saved weight distribution plot to {outpath}")


def plot_degree_distribution(A, figs_dir):
    """Plot histograms of in-degree and out-degree."""
    out_deg, in_deg = compute_degrees(A)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Out-degree
    axes[0].hist(out_deg, bins=50, color='darkblue', alpha=0.7, edgecolor='black')
    axes[0].set_xlabel('Degré sortant (out-degree)')
    axes[0].set_ylabel('Nombre de stations')
    axes[0].set_title('Distribution du degré sortant')
    axes[0].set_yscale('log')
    axes[0].grid(True, alpha=0.3)

    # In-degree
    axes[1].hist(in_deg, bins=50, color='darkgreen', alpha=0.7, edgecolor='black')
    axes[1].set_xlabel('Degré entrant (in-degree)')
    axes[1].set_ylabel('Nombre de stations')
    axes[1].set_title('Distribution du degré entrant')
    axes[1].set_yscale('log')
    axes[1].grid(True, alpha=0.3)

    plt.tight_layout()
    outpath = os.path.join(figs_dir, '21_A_degree_distribution.png')
    plt.savefig(outpath, dpi=100)
    plt.close()
    logger.info(f"Saved degree distribution plot to {outpath}")


def main():
    report_dir = 'reports'
    figs_dir = 'figs'
    outputs_dir = 'outputs'

    mkdir_p(report_dir)
    mkdir_p(figs_dir)
    mkdir_p(outputs_dir)

    logger.info("=" * 80)
    logger.info("Script 02: Connectivity Analysis")
    logger.info("=" * 80)

    # Load and clean journeys
    logger.info("Loading journeys...")
    journeys = load_journeys(DATA_PATHS['JOURNEYS'])
    journeys_clean = clean_journeys(journeys)

    # Build connectivity matrix from journeys
    logger.info("Building connectivity matrix from cleaned journeys...")
    A_data, station_id_map = build_connectivity_matrix(journeys_clean)

    # Save figures
    logger.info("Generating figures...")
    plot_weight_distribution(A_data, figs_dir)
    plot_degree_distribution(A_data, figs_dir)

    # Save matrices and mappings
    logger.info("Saving outputs...")

    # Save A_data as CSR in NPZ format
    A_npz_path = os.path.join(outputs_dir, 'A_data.npz')
    sparse.save_npz(A_npz_path, A_data)
    logger.info(f"Saved A_data to {A_npz_path}")

    # Save station ID mapping
    mapping_df = pd.DataFrame([
        {'station_id': sid, 'matrix_index': idx}
        for sid, idx in station_id_map.items()
    ])
    mapping_df = mapping_df.sort_values('matrix_index')
    mapping_csv_path = os.path.join(outputs_dir, 'station_index_mapping.csv')
    mapping_df.to_csv(mapping_csv_path, index=False)
    logger.info(f"Saved station mapping to {mapping_csv_path}")

    # Summary
    logger.info("=" * 80)
    logger.info("Summary")
    logger.info("=" * 80)
    logger.info(f"Connectivity matrix: {A_data.shape[0]} stations")
    logger.info(f"Total edges (nnz): {A_data.nnz}")
    logger.info(f"Total trip weight: {A_data.sum():.0f}")
    logger.info(f"Sparsity: {1.0 - (A_data.nnz / (A_data.shape[0]**2)):.4f}")
    logger.info(f"\nOutputs:")
    logger.info(f"  - Figures: {os.path.join(figs_dir, '2*.png')}")
    logger.info(f"  - Matrix: {A_npz_path}")
    logger.info(f"  - Mapping: {mapping_csv_path}")
    logger.info("=" * 80)


if __name__ == '__main__':
    main()
