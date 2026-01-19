"""Graph visualization utilities for geographic network plotting.

Provides functions to filter edges by weight, prepare edge dataframes with
geographic coordinates, and utilities for plotting network graphs on maps.
"""
from typing import List, Tuple, Optional
import numpy as np
import pandas as pd
from scipy import sparse

from src.utils.logging import get_logger

logger = get_logger("src.graph.graph_viz")


def filter_edges_by_weight(
    A: sparse.csr_matrix,
    quantile: float = 0.995
) -> List[Tuple[int, int, float]]:
    """Filter edges by weight threshold (quantile).

    Args:
        A: CSR sparse matrix where A[i, j] = weight from i to j
        quantile: Keep edges with weight >= this quantile (0-1)

    Returns:
        List of tuples (i, j, weight) for edges above threshold
    """
    # Get all nonzero weights
    weights = A.data
    
    if len(weights) == 0:
        logger.warning("Matrix A has no nonzero weights")
        return []

    # Compute threshold
    threshold = np.quantile(weights, quantile)
    logger.info(f"filter_edges_by_weight: quantile={quantile:.3f}, threshold={threshold:.1f}")

    # Find edges above threshold
    A_coo = A.tocoo()
    edges = []
    
    for i, j, w in zip(A_coo.row, A_coo.col, A_coo.data):
        if w >= threshold:
            edges.append((int(i), int(j), float(w)))

    logger.info(f"  Total edges: {len(A_coo.data)}")
    logger.info(f"  Filtered edges: {len(edges)} ({100*len(edges)/len(A_coo.data):.2f}%)")

    return edges


def build_edge_dataframe(
    A: sparse.csr_matrix,
    stations_enriched: pd.DataFrame,
    quantile: float = 0.995
) -> pd.DataFrame:
    """Build dataframe of edges with geographic coordinates.

    Args:
        A: CSR sparse matrix
        stations_enriched: DataFrame with columns [index, latitude, longitude, ...]
        quantile: Weight quantile threshold

    Returns:
        DataFrame with columns:
            [i, j, weight, lat_i, lon_i, lat_j, lon_j, station_name_i, station_name_j]
        Edges with missing coordinates are excluded.
    """
    # Filter edges
    edges = filter_edges_by_weight(A, quantile=quantile)

    if len(edges) == 0:
        logger.warning("No edges after filtering")
        return pd.DataFrame()

    # Build dataframe
    edge_data = []
    
    # Create index lookup for fast access
    stations_indexed = stations_enriched.set_index('index')

    n_missing_coords = 0
    for i, j, w in edges:
        # Get station info for i and j
        try:
            station_i = stations_indexed.loc[i]
            station_j = stations_indexed.loc[j]
        except KeyError:
            logger.warning(f"Missing station in index: i={i} or j={j}")
            continue

        lat_i = station_i.get('latitude', np.nan)
        lon_i = station_i.get('longitude', np.nan)
        lat_j = station_j.get('latitude', np.nan)
        lon_j = station_j.get('longitude', np.nan)

        # Skip if any coordinate is missing
        if pd.isna(lat_i) or pd.isna(lon_i) or pd.isna(lat_j) or pd.isna(lon_j):
            n_missing_coords += 1
            continue

        edge_data.append({
            'i': i,
            'j': j,
            'weight': w,
            'lat_i': lat_i,
            'lon_i': lon_i,
            'lat_j': lat_j,
            'lon_j': lon_j,
            'station_name_i': station_i.get('station_name', 'Unknown'),
            'station_name_j': station_j.get('station_name', 'Unknown'),
        })

    if n_missing_coords > 0:
        logger.info(f"  Excluded {n_missing_coords} edges due to missing coordinates")

    edges_df = pd.DataFrame(edge_data)
    logger.info(f"  Final edge dataframe: {len(edges_df)} edges")

    return edges_df


def get_map_bounds(
    stations: pd.DataFrame,
    margin: float = 0.01
) -> Tuple[float, float, float, float]:
    """Compute geographic bounds for map plotting.

    Args:
        stations: DataFrame with latitude, longitude columns
        margin: Fractional margin to add around bounds (0.01 = 1%)

    Returns:
        (lon_min, lon_max, lat_min, lat_max)
    """
    # Filter out NaN coordinates
    valid = stations[['latitude', 'longitude']].dropna()

    if len(valid) == 0:
        logger.warning("No valid coordinates for bounds")
        return (-0.2, 0.0, 51.4, 51.6)  # Default London bounds

    lat_min = valid['latitude'].min()
    lat_max = valid['latitude'].max()
    lon_min = valid['longitude'].min()
    lon_max = valid['longitude'].max()

    # Add margin
    lat_range = lat_max - lat_min
    lon_range = lon_max - lon_min
    
    lat_min -= margin * lat_range
    lat_max += margin * lat_range
    lon_min -= margin * lon_range
    lon_max += margin * lon_range

    logger.info(f"Map bounds: lon=[{lon_min:.3f}, {lon_max:.3f}], lat=[{lat_min:.3f}, {lat_max:.3f}]")

    return (lon_min, lon_max, lat_min, lat_max)


def normalize_weights(
    weights: np.ndarray,
    min_val: float = 0.1,
    max_val: float = 1.0
) -> np.ndarray:
    """Normalize weights to [min_val, max_val] range for visualization.

    Args:
        weights: Array of weights
        min_val: Minimum normalized value
        max_val: Maximum normalized value

    Returns:
        Normalized weights
    """
    if len(weights) == 0:
        return weights

    w_min = np.min(weights)
    w_max = np.max(weights)

    if w_max == w_min:
        return np.full_like(weights, (min_val + max_val) / 2)

    # Linear scaling
    normalized = min_val + (max_val - min_val) * (weights - w_min) / (w_max - w_min)

    return normalized
