"""Module for building and analyzing station connectivity matrices.

Provides functions to construct weighted directed graphs from journey data,
with support for sparse matrix representations (CSR format).
"""
from typing import Tuple, Dict, Optional
import numpy as np
import pandas as pd
from scipy import sparse

from src.utils.logging import get_logger

logger = get_logger("src.graph.connectivity")


def build_connectivity_matrix(
    journeys_df: pd.DataFrame,
    station_id_map: Optional[Dict[int, int]] = None
) -> Tuple[sparse.csr_matrix, Dict[int, int]]:
    """Build weighted directed connectivity matrix from journeys.

    Args:
        journeys_df: DataFrame with columns 'start_station_id', 'end_station_id'
        station_id_map: Optional mapping {station_id: index}. If None, auto-generated.

    Returns:
        A_csr: sparse CSR matrix where A[i, j] = number of trips from station i to j
        station_id_map: dict mapping original station_id to matrix index
    """
    # Get unique station IDs from journeys
    start_ids = journeys_df['start_station_id'].dropna().unique()
    end_ids = journeys_df['end_station_id'].dropna().unique()
    all_station_ids = np.unique(np.concatenate([start_ids, end_ids]))

    if station_id_map is None:
        # Create mapping: station_id -> index (0-based)
        station_id_map = {sid: idx for idx, sid in enumerate(sorted(all_station_ids))}

    n_stations = len(station_id_map)
    logger.info(f"build_connectivity_matrix: n_stations={n_stations}")

    # Build COO format for efficient construction
    row_indices = []
    col_indices = []
    data = []

    # Count trips per (start, end) pair
    trips_count = journeys_df.groupby(
        ['start_station_id', 'end_station_id']
    ).size().reset_index(name='count')

    for _, row in trips_count.iterrows():
        start_id = int(row['start_station_id'])
        end_id = int(row['end_station_id'])
        count = int(row['count'])

        # Skip if station not in map (should not happen, but defensive)
        if start_id not in station_id_map or end_id not in station_id_map:
            continue

        i = station_id_map[start_id]
        j = station_id_map[end_id]
        row_indices.append(i)
        col_indices.append(j)
        data.append(count)

    # Create COO matrix, then convert to CSR
    A_coo = sparse.coo_matrix(
        (data, (row_indices, col_indices)),
        shape=(n_stations, n_stations)
    )
    A_csr = A_coo.tocsr()

    total_trips = np.sum(data)
    nnz = A_csr.nnz
    sparsity = 1.0 - (nnz / (n_stations * n_stations))
    logger.info(
        f"  total_trips={total_trips}, nnz={nnz}, sparsity={sparsity:.4f}"
    )

    return A_csr, station_id_map


def compute_degrees(A: sparse.csr_matrix) -> Tuple[np.ndarray, np.ndarray]:
    """Compute in-degree and out-degree for each node.

    Args:
        A: CSR sparse matrix where A[i, j] = weight from i to j

    Returns:
        out_degree: (n_nodes,) array of out-degrees (row sums)
        in_degree: (n_nodes,) array of in-degrees (col sums)
    """
    out_degree = np.array(A.sum(axis=1)).flatten()
    in_degree = np.array(A.sum(axis=0)).flatten()

    return out_degree, in_degree


def get_top_hubs(
    A: sparse.csr_matrix,
    station_id_map: Dict[int, int],
    top_n: int = 20,
    metric: str = "out_degree"
) -> pd.DataFrame:
    """Get top stations by degree or total weight.

    Args:
        A: CSR sparse matrix
        station_id_map: dict mapping station_id -> index
        top_n: number of top stations to return
        metric: "out_degree", "in_degree", "out_weight", "in_weight"

    Returns:
        DataFrame with columns: [station_id, index, rank, value]
    """
    out_degree, in_degree = compute_degrees(A)

    # Create reverse mapping
    idx_to_sid = {idx: sid for sid, idx in station_id_map.items()}

    if metric == "out_degree":
        scores = out_degree
    elif metric == "in_degree":
        scores = in_degree
    elif metric == "out_weight":
        scores = out_degree  # Same as out_degree for unweighted
    elif metric == "in_weight":
        scores = in_degree  # Same as in_degree for unweighted
    else:
        raise ValueError(f"Unknown metric: {metric}")

    # Top N indices
    top_indices = np.argsort(-scores)[:top_n]

    result = []
    for rank, idx in enumerate(top_indices, 1):
        sid = idx_to_sid.get(idx, -1)
        result.append({
            'station_id': sid,
            'index': idx,
            'rank': rank,
            'value': scores[idx]
        })

    return pd.DataFrame(result)
