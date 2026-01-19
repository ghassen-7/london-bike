"""Script 02b: Build enriched stations table aligned with A_data mapping.

Merges the original stations.csv (773 stations) with the connectivity matrix mapping
(778 stations) to create a unified stations_enriched table with exactly 778 rows.

For stations that appear in journeys but not in stations.csv, fills missing values
with NaN or defaults.

Execute from project root:
    python scripts/02b_build_stations_enriched.py
"""
import sys
import pathlib

project_root = pathlib.Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import os
import numpy as np
import pandas as pd
from datetime import datetime

from src.utils.config import DATA_PATHS
from src.utils.paths import mkdir_p
from src.utils.logging import get_logger
from src.data.loaders import load_stations

logger = get_logger('scripts.02b_build_stations_enriched')


def main():
    outputs_dir = 'outputs'
    mkdir_p(outputs_dir)

    logger.info("=" * 80)
    logger.info("Script 02b: Build Enriched Stations Table")
    logger.info("=" * 80)

    # Load original stations
    logger.info("Loading stations.csv...")
    stations = load_stations(DATA_PATHS['STATIONS'])
    n_original = len(stations)
    logger.info(f"  Loaded {n_original} stations from stations.csv")
    logger.info(f"  Columns: {list(stations.columns)}")

    # Load station index mapping from connectivity analysis
    mapping_path = os.path.join(outputs_dir, 'station_index_mapping.csv')
    if not os.path.exists(mapping_path):
        logger.error(f"Mapping file not found: {mapping_path}")
        logger.error("Please run scripts/02_connectivity_analysis.py first")
        return

    logger.info(f"Loading station mapping from {mapping_path}...")
    mapping = pd.read_csv(mapping_path)
    n_mapped = len(mapping)
    logger.info(f"  Loaded mapping for {n_mapped} stations")
    logger.info(f"  Mapping columns: {list(mapping.columns)}")

    # Create enriched stations table
    # Start with the mapping (one row per matrix index)
    stations_enriched = mapping.copy()

    # Rename column for clarity
    stations_enriched = stations_enriched.rename(columns={'matrix_index': 'index'})

    # Merge with original stations on station_id
    # Use left merge to preserve all rows from mapping
    logger.info("Merging with original stations data...")
    stations_enriched = stations_enriched.merge(
        stations,
        left_on='station_id',
        right_on='station_id',
        how='left'
    )

    # Log which stations were not found in original data
    missing_mask = stations_enriched['capacity'].isna()
    n_missing = missing_mask.sum()
    if n_missing > 0:
        logger.warning(f"  {n_missing} stations from journeys not found in stations.csv")
        missing_ids = stations_enriched[missing_mask]['station_id'].values
        logger.info(f"  Missing station IDs: {sorted(missing_ids)}")
        
        # Fill missing values with defaults
        logger.info("  Filling missing values with defaults...")
        stations_enriched.loc[missing_mask, 'capacity'] = 0  # Unknown capacity
        stations_enriched.loc[missing_mask, 'latitude'] = np.nan  # Keep NaN for coords
        stations_enriched.loc[missing_mask, 'longitude'] = np.nan
        stations_enriched.loc[missing_mask, 'station_name'] = 'Unknown'  # Default name

    # Ensure we have exactly n_mapped rows
    assert len(stations_enriched) == n_mapped, \
        f"Expected {n_mapped} rows, got {len(stations_enriched)}"

    # Sort by index for clarity
    stations_enriched = stations_enriched.sort_values('index').reset_index(drop=True)

    logger.info(f"\nEnriched stations table:")
    logger.info(f"  Total rows: {len(stations_enriched)}")
    logger.info(f"  Columns: {list(stations_enriched.columns)}")
    logger.info(f"  Complete rows (no NaN in coords): {(~stations_enriched[['latitude', 'longitude']].isna().any(axis=1)).sum()}")
    logger.info(f"  Rows with missing coordinates: {stations_enriched[['latitude', 'longitude']].isna().any(axis=1).sum()}")

    # Save to CSV
    csv_path = os.path.join(outputs_dir, 'stations_enriched.csv')
    stations_enriched.to_csv(csv_path, index=False)
    logger.info(f"\nSaved to {csv_path}")

    # Display sample rows
    logger.info("\nSample rows (first 5):")
    for idx, row in stations_enriched.head(5).iterrows():
        logger.info(f"  {int(row['index']):3d}: station_id={int(row['station_id']):4d}, "
                    f"name={row.get('station_name', 'N/A')}")

    logger.info("\nSample rows (stations with missing coordinates):")
    missing_coords = stations_enriched[stations_enriched[['latitude', 'longitude']].isna().any(axis=1)].head(3)
    if len(missing_coords) > 0:
        for idx, row in missing_coords.iterrows():
            logger.info(f"  {int(row['index']):3d}: station_id={int(row['station_id']):4d}, "
                        f"name={row.get('station_name', 'N/A')} [MISSING COORDS]")
    else:
        logger.info("  None")

    logger.info("\n" + "=" * 80)
    logger.info("Summary")
    logger.info("=" * 80)
    logger.info(f"Original stations.csv: {n_original} stations")
    logger.info(f"Connectivity mapping: {n_mapped} stations")
    logger.info(f"New stations (not in stations.csv): {n_missing}")
    logger.info(f"Enriched stations table: {len(stations_enriched)} rows")
    logger.info("=" * 80)


if __name__ == '__main__':
    main()
