"""Metrics and light computations for the Streamlit app."""

import numpy as np
import pandas as pd
from typing import Optional, Dict, Any
from scipy import sparse
from sklearn.metrics import silhouette_score


def compute_matrix_stats(A: sparse.csr_matrix) -> Dict[str, Any]:
    """
    Compute basic statistics for connectivity matrix A.
    
    Args:
        A: Sparse CSR matrix (N x N)
    
    Returns:
        Dict with stats: shape, nnz, sparsity, total_weight, etc.
    """
    N = A.shape[0]
    nnz = A.nnz
    total_weight = float(A.sum())
    sparsity = 1.0 - (nnz / (N * N))
    
    # Degree statistics
    out_degree = np.array(A.sum(axis=1)).flatten()
    in_degree = np.array(A.sum(axis=0)).flatten()
    
    stats = {
        "N": N,
        "nnz": nnz,
        "sparsity": sparsity,
        "total_weight": total_weight,
        "avg_weight": total_weight / nnz if nnz > 0 else 0,
        "out_degree_mean": float(np.mean(out_degree)),
        "out_degree_median": float(np.median(out_degree)),
        "out_degree_max": float(np.max(out_degree)),
        "in_degree_mean": float(np.mean(in_degree)),
        "in_degree_median": float(np.median(in_degree)),
        "in_degree_max": float(np.max(in_degree)),
    }
    
    return stats


def compute_svd_cumulative_variance(
    explained_variance_ratio: np.ndarray,
) -> np.ndarray:
    """
    Compute cumulative variance explained.
    
    Args:
        explained_variance_ratio: Array of variance ratios per component
    
    Returns:
        Cumulative variance array
    """
    return np.cumsum(explained_variance_ratio)


def find_n_components_for_variance(
    explained_variance_ratio: np.ndarray, target_variance: float = 0.80
) -> int:
    """
    Find number of components to reach target variance.
    
    Args:
        explained_variance_ratio: Array of variance ratios
        target_variance: Target cumulative variance (default 0.80)
    
    Returns:
        Number of components needed
    """
    cumvar = compute_svd_cumulative_variance(explained_variance_ratio)
    n = np.searchsorted(cumvar, target_variance) + 1
    return int(n)


def compute_silhouette_from_labels(
    Z: np.ndarray, labels: np.ndarray, sample_size: Optional[int] = None
) -> float:
    """
    Compute silhouette score (optionally on a sample for speed).
    
    Args:
        Z: Embedding matrix (N x d)
        labels: Cluster labels (N,)
        sample_size: If provided, compute on random sample
    
    Returns:
        Silhouette score
    """
    if sample_size and len(Z) > sample_size:
        indices = np.random.choice(len(Z), sample_size, replace=False)
        Z_sample = Z[indices]
        labels_sample = labels[indices]
    else:
        Z_sample = Z
        labels_sample = labels
    
    # Check if we have at least 2 clusters
    if len(np.unique(labels_sample)) < 2:
        return 0.0
    
    try:
        score = silhouette_score(Z_sample, labels_sample, metric="euclidean")
        return float(score)
    except Exception:
        return 0.0


def compute_gmm_uncertainty(responsibilities: np.ndarray) -> np.ndarray:
    """
    Compute uncertainty as 1 - max(responsibility).
    
    Args:
        responsibilities: GMM responsibilities (N x K)
    
    Returns:
        Uncertainty array (N,)
    """
    max_prob = np.max(responsibilities, axis=1)
    uncertainty = 1.0 - max_prob
    return uncertainty


def summarize_clustering(
    labels: np.ndarray, stations: Optional[pd.DataFrame] = None
) -> pd.DataFrame:
    """
    Summarize clustering: cluster sizes and optionally top stations.
    
    Args:
        labels: Cluster labels (N,)
        stations: Optional DataFrame with station info
    
    Returns:
        Summary DataFrame
    """
    unique_labels = np.unique(labels)
    summary = []
    
    for label in unique_labels:
        count = np.sum(labels == label)
        pct = 100 * count / len(labels)
        summary.append({"Cluster": int(label), "Count": count, "Percentage": pct})
    
    return pd.DataFrame(summary)


def compute_key_eda_metrics(journeys: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute key EDA metrics from journeys DataFrame.
    
    Args:
        journeys: DataFrame with 'duration' column
    
    Returns:
        Dict with key metrics
    """
    metrics = {
        "total_journeys": len(journeys),
        "duration_median": float(journeys["duration"].median()),
        "duration_mean": float(journeys["duration"].mean()),
        "duration_q95": float(journeys["duration"].quantile(0.95)),
        "duration_max": float(journeys["duration"].max()),
    }
    return metrics
