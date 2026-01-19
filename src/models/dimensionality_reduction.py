"""Dimensionality reduction models for connectivity matrices.

Provides TruncatedSVD-based dimension reduction for sparse matrices,
variance analysis, and component selection utilities.
"""
from typing import Tuple, Optional
import numpy as np
import matplotlib.pyplot as plt
from scipy import sparse
from sklearn.decomposition import TruncatedSVD

from src.utils.logging import get_logger

logger = get_logger("src.models.dimensionality_reduction")


def compute_svd(
    A: sparse.csr_matrix,
    n_components: int,
    random_state: int = 42
) -> Tuple[np.ndarray, np.ndarray]:
    """Apply Truncated SVD to sparse matrix.

    Args:
        A: CSR sparse matrix (n_stations, n_stations)
        n_components: Number of components to compute
        random_state: Random seed for reproducibility

    Returns:
        Z: Low-dimensional embedding (n_stations, n_components)
        explained_variance_ratio: Variance explained by each component
    """
    logger.info(f"compute_svd: n_components={n_components}, random_state={random_state}")
    
    # Check n_components is valid
    max_components = min(A.shape[0], A.shape[1]) - 1
    if n_components > max_components:
        logger.warning(f"  n_components={n_components} > max={max_components}, clipping")
        n_components = max_components

    # Apply TruncatedSVD
    svd = TruncatedSVD(
        n_components=n_components,
        random_state=random_state,
        algorithm='randomized'
    )
    
    Z = svd.fit_transform(A)
    
    explained_variance_ratio = svd.explained_variance_ratio_
    total_var = np.sum(explained_variance_ratio)
    
    logger.info(f"  Embedding shape: {Z.shape}")
    logger.info(f"  Total variance explained: {total_var:.4f} ({total_var*100:.2f}%)")
    
    return Z, explained_variance_ratio


def plot_explained_variance(
    explained_variance_ratio: np.ndarray,
    outpath: str,
    highlight_threshold: float = 0.80
):
    """Plot cumulative explained variance curve.

    Args:
        explained_variance_ratio: Array of variance ratios per component
        outpath: Output file path
        highlight_threshold: Threshold to highlight (e.g., 0.80 for 80%)
    """
    logger.info(f"Plotting explained variance to {outpath}...")
    
    n_components = len(explained_variance_ratio)
    cumulative_variance = np.cumsum(explained_variance_ratio)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5), facecolor='white')
    
    # Individual variance
    ax1.bar(
        range(1, n_components + 1),
        explained_variance_ratio,
        color='steelblue',
        alpha=0.7,
        edgecolor='black',
        linewidth=0.5
    )
    ax1.set_xlabel('Composante', fontsize=11)
    ax1.set_ylabel('Variance expliquée', fontsize=11)
    ax1.set_title('Variance expliquée par composante', fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3, axis='y')
    
    # Cumulative variance
    ax2.plot(
        range(1, n_components + 1),
        cumulative_variance,
        marker='o',
        linewidth=2,
        markersize=4,
        color='darkgreen'
    )
    
    # Highlight threshold
    if highlight_threshold is not None:
        ax2.axhline(
            highlight_threshold,
            color='red',
            linestyle='--',
            linewidth=1.5,
            label=f'Seuil {highlight_threshold*100:.0f}%'
        )
        
        # Find component at threshold
        idx_threshold = np.searchsorted(cumulative_variance, highlight_threshold)
        if idx_threshold < n_components:
            ax2.axvline(
                idx_threshold + 1,
                color='red',
                linestyle='--',
                linewidth=1.5,
                alpha=0.5
            )
            ax2.plot(
                idx_threshold + 1,
                cumulative_variance[idx_threshold],
                'ro',
                markersize=8
            )
    
    ax2.set_xlabel('Nombre de composantes', fontsize=11)
    ax2.set_ylabel('Variance cumulée', fontsize=11)
    ax2.set_title('Variance cumulée expliquée', fontsize=12, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim(0, 1.05)
    ax2.legend(loc='lower right')
    
    plt.tight_layout()
    plt.savefig(outpath, dpi=150, facecolor='white')
    plt.close()
    
    logger.info(f"  Saved to {outpath}")


def select_n_components_by_variance(
    explained_variance_ratio: np.ndarray,
    threshold: float = 0.80
) -> int:
    """Select number of components to reach variance threshold.

    Args:
        explained_variance_ratio: Array of variance ratios
        threshold: Target cumulative variance (0-1)

    Returns:
        n_components: Number of components needed to reach threshold
    """
    cumulative_variance = np.cumsum(explained_variance_ratio)
    idx = np.searchsorted(cumulative_variance, threshold)
    
    # Add 1 because idx is 0-based, and ensure at least 1 component
    n_components = max(1, min(idx + 1, len(explained_variance_ratio)))
    
    actual_variance = cumulative_variance[n_components - 1]
    logger.info(
        f"select_n_components_by_variance: threshold={threshold:.2f}, "
        f"selected={n_components}, actual_variance={actual_variance:.4f}"
    )
    
    return n_components


def find_elbow_point(
    explained_variance_ratio: np.ndarray,
    method: str = 'derivative'
) -> int:
    """Find elbow point in variance curve.

    Args:
        explained_variance_ratio: Array of variance ratios
        method: 'derivative' or 'distance'

    Returns:
        n_components: Index of elbow point
    """
    cumulative_variance = np.cumsum(explained_variance_ratio)
    
    if method == 'derivative':
        # Find where second derivative changes most
        first_deriv = np.diff(cumulative_variance)
        second_deriv = np.diff(first_deriv)
        
        # Elbow is where second derivative is most negative (steepest decline in slope)
        elbow_idx = np.argmin(second_deriv) + 2  # +2 due to double diff
        
    elif method == 'distance':
        # Distance from point to line connecting first and last points
        n = len(cumulative_variance)
        x = np.arange(n)
        
        # Line from (0, y[0]) to (n-1, y[n-1])
        x1, y1 = 0, cumulative_variance[0]
        x2, y2 = n - 1, cumulative_variance[-1]
        
        # Distance from each point to this line
        distances = np.abs((y2 - y1) * x - (x2 - x1) * cumulative_variance + x2 * y1 - y2 * x1)
        distances /= np.sqrt((y2 - y1)**2 + (x2 - x1)**2)
        
        elbow_idx = np.argmax(distances)
    else:
        raise ValueError(f"Unknown method: {method}")
    
    # Ensure valid range
    elbow_idx = max(1, min(elbow_idx, len(explained_variance_ratio) - 1))
    
    logger.info(
        f"find_elbow_point: method={method}, elbow_idx={elbow_idx}, "
        f"cumulative_variance={cumulative_variance[elbow_idx - 1]:.4f}"
    )
    
    return elbow_idx
