"""EDA feature engineering utilities.

Fonctions réutilisables pour nettoyer/enrichir le jeu de trajets et merger avec stations.
"""
from typing import Tuple
import pandas as pd

from src.utils.logging import get_logger

logger = get_logger("src.features.eda_features")


def _to_snake(s: str) -> str:
    return (
        s.strip()
        .lower()
        .replace(" ", "_")
        .replace("-", "_")
        .replace("/", "_")
    )


def clean_journeys(df: pd.DataFrame) -> pd.DataFrame:
    """Nettoie le DataFrame journeys.

    - Renomme colonnes en snake_case
    - Cast des types numériques (duration, ids, year/month/day/hour/minute)
    - Supprime trajets avec station ids manquants
    - Supprime trajets avec duration <= 0
    - Logue les suppressions
    """
    n_before = df.shape[0]

    # rename columns to snake_case
    rename = {c: _to_snake(c) for c in df.columns}
    df = df.rename(columns=rename)

    # Common column names we try to coerce
    col_map = {
        'duration': ['journey_duration', 'duration', 'tripduration', 'duration_sec'],
        'start_station_id': ['start_station_id', 'start_station', 'from_station_id', 'from_station'],
        'end_station_id': ['end_station_id', 'end_station', 'to_station_id', 'to_station'],
        'start_year': ['start_year', 'start_years'],
        'start_month': ['start_month'],
        'start_date': ['start_date', 'start_day', 'start_day_of_month', 'startday'],
        'start_hour': ['start_hour', 'starttime_hour', 'start_hour_of_day'],
        'start_minute': ['start_minute', 'start_min'],
        'end_year': ['end_year'],
        'end_month': ['end_month'],
        'end_date_col': ['end_date', 'end_day', 'end_day_of_month'],
        'end_hour': ['end_hour'],
        'end_minute': ['end_minute'],
    }

    # helper to find actual column name
    def find_col(candidates):
        for c in candidates:
            if c in df.columns:
                return c
        return None

    # map to canonical names if found
    for canon, cand_list in col_map.items():
        found = find_col(cand_list)
        if found and found != canon:
            df = df.rename(columns={found: canon})

    # Cast numeric types
    if 'duration' in df.columns:
        df['duration'] = pd.to_numeric(df['duration'], errors='coerce')
    for col in ['start_station_id', 'end_station_id', 'start_year', 'start_month', 'start_date', 'start_hour', 'start_minute', 'end_year', 'end_month', 'end_date_col', 'end_hour', 'end_minute']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    # Drop rows with missing station ids
    missing_start = df['start_station_id'].isna().sum() if 'start_station_id' in df.columns else 0
    missing_end = df['end_station_id'].isna().sum() if 'end_station_id' in df.columns else 0
    df = df.dropna(subset=[c for c in ['start_station_id', 'end_station_id'] if c in df.columns])

    # Drop non-positive durations
    removed_nonpos = 0
    if 'duration' in df.columns:
        removed_nonpos = int((df['duration'] <= 0).sum())
        df = df[df['duration'] > 0]

    n_after = df.shape[0]
    logger.info(f"clean_journeys: before={n_before} after={n_after} removed_missing_start={missing_start} removed_missing_end={missing_end} removed_nonpositive_duration={removed_nonpos}")

    return df


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute start_datetime, end_datetime, day_of_week, is_weekend, hour_bin.

    Version vectorisée: construit start_datetime/end_datetime à partir des colonnes
    year/month/day/hour/minute via pd.to_datetime(dict(...), errors='coerce') pour éviter apply et warnings.
    """
    df = df.copy()

    invalid_start = 0
    invalid_end = 0

    # Vectorised start datetime
    start_cols = ['start_year', 'start_month', 'start_date', 'start_hour', 'start_minute']
    if set(start_cols).issubset(df.columns):
        # prepare numeric columns; coerce errors -> NaN
        start_dict = {
            'year': pd.to_numeric(df['start_year'], errors='coerce'),
            'month': pd.to_numeric(df['start_month'], errors='coerce'),
            'day': pd.to_numeric(df['start_date'], errors='coerce'),
            'hour': pd.to_numeric(df['start_hour'], errors='coerce'),
            'minute': pd.to_numeric(df['start_minute'], errors='coerce')
        }
        df['start_datetime'] = pd.to_datetime(start_dict, errors='coerce')
    else:
        # try parsing a single start datetime-like column
        parsed = False
        for candidate in ['start_datetime', 'start_time', 'start_date']:
            if candidate in df.columns:
                df['start_datetime'] = pd.to_datetime(df[candidate], errors='coerce')
                parsed = True
                break
        if not parsed:
            df['start_datetime'] = pd.NaT

    if 'start_datetime' in df.columns:
        invalid_start = int(df['start_datetime'].isna().sum())
        df['day_of_week'] = df['start_datetime'].dt.dayofweek
        df['is_weekend'] = df['day_of_week'].isin([5, 6])
        df['hour_bin'] = df['start_datetime'].dt.hour
    else:
        df['day_of_week'] = pd.NA
        df['is_weekend'] = pd.NA
        df['hour_bin'] = pd.NA

    # Vectorised end datetime
    # note: some loaders renamed end date column to 'end_date_col'
    end_date_col = 'end_date_col' if 'end_date_col' in df.columns else ('end_date' if 'end_date' in df.columns else None)
    end_cols = ['end_year', 'end_month', end_date_col, 'end_hour', 'end_minute'] if end_date_col else []
    if end_date_col and set(end_cols).issubset(df.columns):
        end_dict = {
            'year': pd.to_numeric(df['end_year'], errors='coerce'),
            'month': pd.to_numeric(df['end_month'], errors='coerce'),
            'day': pd.to_numeric(df[end_date_col], errors='coerce'),
            'hour': pd.to_numeric(df['end_hour'], errors='coerce'),
            'minute': pd.to_numeric(df['end_minute'], errors='coerce')
        }
        df['end_datetime'] = pd.to_datetime(end_dict, errors='coerce')
    else:
        parsed = False
        for candidate in ['end_datetime', 'end_time', 'end_date']:
            if candidate in df.columns:
                df['end_datetime'] = pd.to_datetime(df[candidate], errors='coerce')
                parsed = True
                break
        if not parsed:
            df['end_datetime'] = pd.NaT

    if 'end_datetime' in df.columns:
        invalid_end = int(df['end_datetime'].isna().sum())

    logger.info(f"add_time_features: invalid_start_datetimes={invalid_start} invalid_end_datetimes={invalid_end}")
    return df


def merge_with_stations(journeys: pd.DataFrame, stations: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Merge journeys with stations on start/end ids.

    Retourne (merged, journeys_unmatched) où journeys_unmatched contient les lignes
    n'ayant pas trouvé de correspondance pour start ou end.
    """
    j = journeys.copy()
    s = stations.copy()

    # Ensure station_id in stations
    if 'station_id' not in s.columns:
        raise ValueError('stations DataFrame must contain station_id column')

    # Merge start
    merged = j.merge(s[['station_id', 'latitude', 'longitude', 'capacity', 'station_name']], how='left', left_on='start_station_id', right_on='station_id', suffixes=('', '_start'))
    merged = merged.rename(columns={
        'latitude': 'start_latitude',
        'longitude': 'start_longitude',
        'capacity': 'start_capacity',
        'station_name': 'start_name'
    })
    # Drop extra station_id column from merge
    if 'station_id' in merged.columns:
        merged = merged.drop(columns=['station_id'])

    # Merge end
    merged = merged.merge(s[['station_id', 'latitude', 'longitude', 'capacity', 'station_name']], how='left', left_on='end_station_id', right_on='station_id', suffixes=('', '_end'))
    merged = merged.rename(columns={
        'latitude': 'end_latitude',
        'longitude': 'end_longitude',
        'capacity': 'end_capacity',
        'station_name': 'end_name'
    })
    if 'station_id' in merged.columns:
        merged = merged.drop(columns=['station_id'])

    # Calculate matching rates
    total = merged.shape[0]
    matched_start = int(merged['start_latitude'].notna().sum())
    matched_end = int(merged['end_latitude'].notna().sum())
    logger.info(f"merge_with_stations: total_journeys={total} matched_start={matched_start} matched_end={matched_end} rate_start={matched_start/total:.3f} rate_end={matched_end/total:.3f}")

    # journeys_unmatched: rows where either start or end info missing
    journeys_unmatched = merged[merged[['start_latitude', 'end_latitude']].isna().any(axis=1)].copy()

    return merged, journeys_unmatched
