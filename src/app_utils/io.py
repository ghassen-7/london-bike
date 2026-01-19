"""I/O utilities for loading figures, data, and reports."""

from pathlib import Path
from typing import Optional, Dict, Any
import pandas as pd
import numpy as np
from scipy import sparse
import json


PROJECT_ROOT = Path(__file__).resolve().parents[2]
FIGS_DIR = PROJECT_ROOT / "figs"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
REPORTS_DIR = PROJECT_ROOT / "reports"
TABLES_DIR = REPORTS_DIR / "tables"


def check_file_exists(filepath: Path, description: str = "File") -> bool:
    """Check if a file exists and return boolean."""
    return filepath.exists()


def load_figure_path(fig_name: str) -> Optional[Path]:
    """
    Get the path to a figure file.
    
    Args:
        fig_name: Name of the figure (e.g., "01_duration_distribution.png")
    
    Returns:
        Path to figure if exists, None otherwise
    """
    fig_path = FIGS_DIR / fig_name
    return fig_path if fig_path.exists() else None


def load_csv(csv_name: str, from_tables: bool = False) -> Optional[pd.DataFrame]:
    """
    Load a CSV file.
    
    Args:
        csv_name: Name of CSV file
        from_tables: If True, look in reports/tables/, else in outputs/
    
    Returns:
        DataFrame if successful, None otherwise
    """
    base_dir = TABLES_DIR if from_tables else OUTPUTS_DIR
    csv_path = base_dir / csv_name
    
    if not csv_path.exists():
        return None
    
    try:
        return pd.read_csv(csv_path)
    except Exception as e:
        print(f"Error loading {csv_path}: {e}")
        return None


def load_npy(npy_name: str) -> Optional[np.ndarray]:
    """
    Load a .npy file from outputs/.
    
    Args:
        npy_name: Name of .npy file
    
    Returns:
        Numpy array if successful, None otherwise
    """
    npy_path = OUTPUTS_DIR / npy_name
    
    if not npy_path.exists():
        return None
    
    try:
        return np.load(npy_path)
    except Exception as e:
        print(f"Error loading {npy_path}: {e}")
        return None


def load_npz_sparse(npz_name: str) -> Optional[sparse.csr_matrix]:
    """
    Load a sparse matrix from .npz file.
    
    Args:
        npz_name: Name of .npz file
    
    Returns:
        Sparse CSR matrix if successful, None otherwise
    """
    npz_path = OUTPUTS_DIR / npz_name
    
    if not npz_path.exists():
        return None
    
    try:
        return sparse.load_npz(npz_path)
    except Exception as e:
        print(f"Error loading {npz_path}: {e}")
        return None


def load_json(json_name: str) -> Optional[Dict[str, Any]]:
    """
    Load a JSON file from outputs/.
    
    Args:
        json_name: Name of JSON file
    
    Returns:
        Dict if successful, None otherwise
    """
    json_path = OUTPUTS_DIR / json_name
    
    if not json_path.exists():
        return None
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {json_path}: {e}")
        return None


def load_markdown(md_name: str) -> Optional[str]:
    """
    Load a markdown file from reports/.
    
    Args:
        md_name: Name of markdown file
    
    Returns:
        File contents as string if successful, None otherwise
    """
    md_path = REPORTS_DIR / md_name
    
    if not md_path.exists():
        return None
    
    try:
        with open(md_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error loading {md_path}: {e}")
        return None


def get_available_figures() -> Dict[str, bool]:
    """
    Check which key figures are available.
    
    Returns:
        Dict mapping figure category to availability
    """
    figures = {
        "eda_duration": load_figure_path("01_duration_distribution.png") is not None,
        "eda_hour": load_figure_path("02_trips_by_hour.png") is not None,
        "eda_day": load_figure_path("03_trips_by_dayofweek.png") is not None,
        "eda_heatmap": load_figure_path("04_heatmap_day_hour.png") is not None,
        "eda_start": load_figure_path("05_top_start_stations.png") is not None,
        "eda_end": load_figure_path("06_top_end_stations.png") is not None,
        "graph_weights": load_figure_path("20_A_weight_distribution.png") is not None,
        "graph_degrees": load_figure_path("21_A_degree_distribution.png") is not None,
        "graph_geo": load_figure_path("30_graph_geo_top_edges.png") is not None,
        "svd_variance": load_figure_path("40_svd_explained_variance.png") is not None,
        "kmeans_elbow": load_figure_path("50_kmeans_elbow.png") is not None,
        "kmeans_silhouette": load_figure_path("51_kmeans_silhouette.png") is not None,
        "kmeans_map": load_figure_path("52_kmeans_clusters_map.png") is not None,
        "gmm_criteria": load_figure_path("60_gmm_bic_aic.png") is not None,
        "gmm_uncertainty": load_figure_path("61_gmm_clusters_uncertainty_map.png") is not None,
    }
    return figures


def get_missing_files_message(category: str) -> str:
    """
    Generate a helpful message for missing files.
    
    Args:
        category: Category of missing files (e.g., "EDA", "SVD")
    
    Returns:
        Formatted message string
    """
    script_map = {
        "EDA": "python scripts/01_eda_q1.py",
        "Connectivity": "python scripts/02_connectivity_analysis.py",
        "Graph": "python scripts/03_graph_visualization.py",
        "SVD": "python scripts/04_dimensionality_reduction.py",
        "K-means": "python scripts/05_clustering_kmeans.py",
        "GMM": "python scripts/06_gmm_clustering.py",
    }
    
    script = script_map.get(category, "python scripts/...")
    
    return f"""
⚠️ **Missing {category} files**

Some required files are not available. Please run:

```bash
{script}
```

This will generate the necessary outputs and figures.
"""
