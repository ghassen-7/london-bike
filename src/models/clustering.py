"""K-means clustering utilities for station embeddings.

Provides helpers to run KMeans, compute silhouette scores, and
evaluate a range of cluster counts.
"""
from typing import Tuple, List
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

from src.utils.logging import get_logger

logger = get_logger("src.models.clustering")


def run_kmeans(Z: np.ndarray, k: int, random_state: int = 42) -> Tuple[np.ndarray, float]:
    """Run KMeans on embedding Z.

    Args:
        Z: Embedding array (n_samples, n_features)
        k: Number of clusters
        random_state: Seed for reproducibility

    Returns:
        labels: Cluster assignments (n_samples,)
        inertia: Sum of squared distances to centroids
    """
    logger.info(f"run_kmeans: k={k}, random_state={random_state}")
    model = KMeans(n_clusters=k, random_state=random_state, n_init="auto")
    labels = model.fit_predict(Z)
    inertia = float(model.inertia_)
    logger.info(f"  inertia={inertia:.2f}")
    return labels, inertia


def compute_silhouette(Z: np.ndarray, labels: np.ndarray) -> float:
    """Compute silhouette score for clustering labels.

    Returns NaN if silhouette cannot be computed (e.g., single cluster).
    """
    unique_labels = np.unique(labels)
    if len(unique_labels) < 2:
        logger.warning("silhouette_score requires at least 2 clusters; returning NaN")
        return float("nan")
    score = float(silhouette_score(Z, labels))
    logger.info(f"  silhouette={score:.4f}")
    return score


def evaluate_k_range(Z: np.ndarray, k_range: List[int], random_state: int = 42) -> pd.DataFrame:
    """Evaluate KMeans over a range of k values.

    Args:
        Z: Embedding array
        k_range: Iterable of k values to test
        random_state: Seed

    Returns:
        DataFrame with columns [k, inertia, silhouette]
    """
    records = []
    for k in k_range:
        logger.info(f"Evaluating k={k}")
        labels, inertia = run_kmeans(Z, k=k, random_state=random_state)
        sil = compute_silhouette(Z, labels)
        records.append({
            "k": k,
            "inertia": inertia,
            "silhouette": sil
        })
    return pd.DataFrame(records)
