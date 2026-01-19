"""Script de sanity check: charge données et écrit un rapport minimal.

Exécuter depuis la racine du projet:
    python scripts/00_sanity_check.py
"""
import sys
import pathlib
# Ensure project root is on sys.path so `import src...` works when script executed directly
project_root = pathlib.Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import os
from datetime import datetime

from src.utils.config import DATA_PATHS
from src.utils.paths import mkdir_p
from src.utils.logging import get_logger
from src.data.loaders import load_stations, load_journeys, load_A, load_mu_z

logger = get_logger("scripts.00_sanity_check")


def _find_station_id_columns(df):
    candidates = ['start_station_id', 'end_station_id', 'from_station_id', 'to_station_id', 'station_id', 'start_station', 'end_station']
    return [c for c in candidates if c in df.columns]


def main():
    report_dir = 'reports'
    mkdir_p(report_dir)
    report_path = os.path.join(report_dir, '00_sanity_check.txt')

    lines = []
    lines.append(f"Sanity check generated at {datetime.utcnow().isoformat()}Z")

    # Load files
    try:
        stations = load_stations(DATA_PATHS['STATIONS'])
        journeys = load_journeys(DATA_PATHS['JOURNEYS'])
    except Exception as e:
        logger.exception("Impossible de charger stations/journeys")
        lines.append(f"ERROR loading stations/journeys: {e}")
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        return

    lines.append(f"Stations: shape={stations.shape}")
    lines.append(f"Journeys: shape={journeys.shape}")

    # --- Data quality checks for stations ---
    dq_lines = []
    dq_lines.append(f"Data quality for stations (generated at {datetime.utcnow().isoformat()}Z)")
    try:
        # Ensure expected columns
        for col in ['station_id', 'latitude', 'longitude', 'capacity', 'station_name']:
            if col not in stations.columns:
                dq_lines.append(f"WARNING: expected column '{col}' not present in stations DataFrame")

        # latitude/longitude stats
        if 'latitude' in stations.columns and 'longitude' in stations.columns:
            lat_min = stations['latitude'].min()
            lat_max = stations['latitude'].max()
            lon_min = stations['longitude'].min()
            lon_max = stations['longitude'].max()
            dq_lines.append(f"Latitude: min={lat_min} max={lat_max}")
            dq_lines.append(f"Longitude: min={lon_min} max={lon_max}")
        else:
            dq_lines.append("Latitude/Longitude columns missing; cannot compute bounds")

        # station_id uniqueness
        if 'station_id' in stations.columns:
            total_st = int(stations.shape[0])
            n_unique = int(stations['station_id'].nunique(dropna=True))
            n_missing_id = int(stations['station_id'].isna().sum())
            n_duplicates = total_st - n_unique
            dq_lines.append(f"Total station rows after cleaning: {total_st}")
            dq_lines.append(f"Unique station_id (non-null): {n_unique}")
            dq_lines.append(f"Missing station_id: {n_missing_id}")
            dq_lines.append(f"Duplicate station_id count (est.): {n_duplicates}")
            if n_duplicates > 0:
                # show up to 10 duplicate ids
                dup_counts = stations.groupby('station_id').size()
                dup_ids = dup_counts[dup_counts > 1].index.tolist()[:10]
                dq_lines.append(f"Example duplicate station_id values (up to 10): {dup_ids}")
        else:
            dq_lines.append("station_id column missing; cannot assess uniqueness")

        dq_lines.append("")
        dq_lines.append("Note: Certaines lignes mal formées ont pu être ignorées lors du chargement pour garantir la qualité des analyses réseau.")
    except Exception as e:
        dq_lines.append(f"ERROR during data quality checks: {e}")

    # Write separate data quality report for stations
    dq_report_path = os.path.join(report_dir, '00_data_quality_stations.txt')
    with open(dq_report_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(dq_lines))

    logger.info(f"Data quality report for stations written to {dq_report_path}")

    # A matrix
    try:
        A = load_A(DATA_PATHS['A_NPY'], DATA_PATHS.get('A_NPZ'))
        a_shape = A.shape
        lines.append(f"A matrix loaded type={type(A)} shape={a_shape}")
    except Exception as e:
        logger.warning(f"A matrix not loaded: {e}")
        A = None
        lines.append(f"A matrix not loaded: {e}")

    # mu_z
    try:
        mu_z = load_mu_z(DATA_PATHS['MU_Z'])
        lines.append(f"mu_z: shape={mu_z.shape}")
    except Exception as e:
        logger.warning(f"mu_z not loaded: {e}")
        mu_z = None
        lines.append(f"mu_z not loaded: {e}")

    # Check station ids matching
    station_id_cols = _find_station_id_columns(journeys)
    if station_id_cols:
        ids_in_j = set()
        for col in station_id_cols:
            ids_in_j.update(journeys[col].dropna().unique().tolist())
        # try to find station id column in stations
        possible_station_id_cols = [c for c in ['id', 'station_id', 'stationId'] if c in stations.columns]
        if possible_station_id_cols:
            sid_col = possible_station_id_cols[0]
            station_ids = set(stations[sid_col].dropna().unique().tolist())
            missing = sorted(list(ids_in_j - station_ids))
            lines.append(f"Journeys station id columns found: {station_id_cols}")
            lines.append(f"Stations id column used: {sid_col} (n_unique={len(station_ids)})")
            lines.append(f"Number of distinct station ids in journeys: {len(ids_in_j)}")
            lines.append(f"Number of station ids missing in stations: {len(missing)}")
            if len(missing) > 0:
                lines.append(f"Example missing ids: {missing[:10]}")
        else:
            lines.append("Aucun champ d'id clair trouvé dans stations pour vérifier matching")
    else:
        lines.append("Aucun champ d'id connu trouvé dans journeys pour vérifier matching")

    # Write report
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    logger.info(f"Sanity report written to {report_path}")


if __name__ == '__main__':
    main()
