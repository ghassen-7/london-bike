"""Script 04: Dimensionality reduction with TruncatedSVD.

Applies SVD to the connectivity matrix A_data to obtain low-dimensional
station embeddings. Tests multiple component counts and selects optimal dimension.

Execute from project root:
    python scripts/04_dimensionality_reduction.py
"""
import sys
import pathlib

project_root = pathlib.Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import os
import numpy as np
import pandas as pd
from scipy import sparse

from src.utils.paths import mkdir_p
from src.utils.logging import get_logger
from src.models.dimensionality_reduction import (
    compute_svd,
    plot_explained_variance,
    select_n_components_by_variance,
    find_elbow_point
)

logger = get_logger('scripts.04_dimensionality_reduction')


def main():
    outputs_dir = 'outputs'
    reports_dir = 'reports'
    figs_dir = 'figs'
    
    mkdir_p(reports_dir)
    mkdir_p(figs_dir)

    logger.info("=" * 80)
    logger.info("Script 04: Dimensionality Reduction (SVD)")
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

    # Test multiple component counts
    test_components = [2, 5, 10, 20, 50, 100]
    logger.info(f"\nTesting n_components: {test_components}")

    variance_results = []
    embeddings = {}

    for n_comp in test_components:
        logger.info(f"\n--- n_components = {n_comp} ---")
        
        try:
            Z, explained_var_ratio = compute_svd(A, n_components=n_comp, random_state=42)
            
            cumulative_var = np.sum(explained_var_ratio)
            
            variance_results.append({
                'n_components': n_comp,
                'cumulative_variance': cumulative_var,
                'first_component_var': explained_var_ratio[0] if len(explained_var_ratio) > 0 else 0,
                'last_component_var': explained_var_ratio[-1] if len(explained_var_ratio) > 0 else 0
            })
            
            embeddings[n_comp] = (Z, explained_var_ratio)
            
            logger.info(f"  Cumulative variance: {cumulative_var:.4f} ({cumulative_var*100:.2f}%)")
            
        except Exception as e:
            logger.error(f"  Error computing SVD with {n_comp} components: {e}")
            continue

    # Save variance results
    variance_df = pd.DataFrame(variance_results)
    variance_csv_path = os.path.join(reports_dir, '04_svd_variance.csv')
    variance_df.to_csv(variance_csv_path, index=False)
    logger.info(f"\nSaved variance results to {variance_csv_path}")

    # Display results table
    logger.info("\nVariance explained by component count:")
    logger.info(variance_df.to_string(index=False))

    # Select optimal n_components
    logger.info("\n" + "=" * 80)
    logger.info("Selecting optimal n_components")
    logger.info("=" * 80)

    # Use highest tested n_components for detailed analysis
    max_test_n = max(test_components)
    if max_test_n not in embeddings:
        logger.error("No valid embeddings computed")
        return

    Z_max, explained_var_max = embeddings[max_test_n]

    # Method 1: 80% variance threshold
    n_comp_80 = select_n_components_by_variance(explained_var_max, threshold=0.80)
    cumvar_80 = np.cumsum(explained_var_max)[n_comp_80 - 1]
    logger.info(f"\nMethod 1 (80% variance): n_components = {n_comp_80} (actual: {cumvar_80:.4f})")

    # Method 2: Elbow point
    n_comp_elbow = find_elbow_point(explained_var_max, method='distance')
    cumvar_elbow = np.cumsum(explained_var_max)[n_comp_elbow - 1] if n_comp_elbow > 0 else 0
    logger.info(f"Method 2 (elbow point): n_components = {n_comp_elbow} (variance: {cumvar_elbow:.4f})")

    # Choose final n_components (prioritize 80% threshold, but cap reasonably)
    if n_comp_80 <= 50:
        n_comp_final = n_comp_80
        selection_method = "80% variance threshold"
    elif n_comp_elbow <= 50:
        n_comp_final = n_comp_elbow
        selection_method = "elbow point"
    else:
        n_comp_final = 50  # Reasonable default
        selection_method = "capped at 50"

    logger.info(f"\n✓ Final selection: n_components = {n_comp_final} ({selection_method})")

    # Compute final embedding with chosen n_components
    logger.info(f"\nComputing final SVD with n_components = {n_comp_final}...")
    Z_final, explained_var_final = compute_svd(A, n_components=n_comp_final, random_state=42)

    cumvar_final = np.sum(explained_var_final)
    logger.info(f"  Final embedding: {Z_final.shape}")
    logger.info(f"  Total variance captured: {cumvar_final:.4f} ({cumvar_final*100:.2f}%)")

    # Save final embedding
    Z_npy_path = os.path.join(outputs_dir, 'Z_svd.npy')
    np.save(Z_npy_path, Z_final)
    logger.info(f"  Saved embedding to {Z_npy_path}")

    # Also save metadata
    metadata = {
        'n_components': int(n_comp_final),
        'selection_method': selection_method,
        'cumulative_variance': float(cumvar_final),
        'shape': [int(s) for s in Z_final.shape],
        'explained_variance_ratio': [float(x) for x in explained_var_final]
    }
    
    import json
    metadata_path = os.path.join(outputs_dir, 'Z_svd_metadata.json')
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    logger.info(f"  Saved metadata to {metadata_path}")

    # Plot explained variance curve (using max components tested)
    logger.info("\nPlotting explained variance curve...")
    plot_path = os.path.join(figs_dir, '40_svd_explained_variance.png')
    plot_explained_variance(explained_var_max, plot_path, highlight_threshold=0.80)

    # Summary
    logger.info("\n" + "=" * 80)
    logger.info("Summary")
    logger.info("=" * 80)
    logger.info(f"Original matrix: {A.shape}")
    logger.info(f"Final embedding: {Z_final.shape}")
    logger.info(f"Dimension reduction: {A.shape[0]} → {n_comp_final}")
    logger.info(f"Variance captured: {cumvar_final*100:.2f}%")
    logger.info(f"\nOutputs:")
    logger.info(f"  - Embedding: {Z_npy_path}")
    logger.info(f"  - Metadata: {metadata_path}")
    logger.info(f"  - Variance table: {variance_csv_path}")
    logger.info(f"  - Variance plot: {plot_path}")
    logger.info("=" * 80)


if __name__ == '__main__':
    main()
