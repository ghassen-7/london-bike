"""Script EDA Q1: nettoie, enrichit, merge et produit tableaux & figures.

Exécuter depuis la racine:
    python scripts/01_eda_q1.py
"""
import sys
import pathlib
# Ensure project root is on sys.path so `import src...` works when script executed directly
project_root = pathlib.Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import os
from pathlib import Path
from datetime import datetime

from src.utils.config import DATA_PATHS
from src.utils.paths import mkdir_p
from src.utils.logging import get_logger
from src.data.loaders import load_stations, load_journeys
from src.features.eda_features import clean_journeys, add_time_features, merge_with_stations
from src.viz.eda_plots import (
    plot_duration_distribution, plot_trips_by_hour, plot_trips_by_dayofweek,
    plot_heatmap_day_hour, plot_top_stations_bar
)
import pandas as pd

logger = get_logger('scripts.01_eda_q1')


def save_csv(df: pd.DataFrame, path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)


def main():
    report_dir = 'reports'
    tables_dir = os.path.join(report_dir, 'tables')
    figs_dir = 'figs'
    mkdir_p(report_dir)
    mkdir_p(tables_dir)
    mkdir_p(figs_dir)

    # Load
    stations = load_stations(DATA_PATHS['STATIONS'])
    journeys = load_journeys(DATA_PATHS['JOURNEYS'])

    N_TOTAL = int(journeys.shape[0])

    # Clean journeys
    journeys_clean = clean_journeys(journeys)
    journeys_t = add_time_features(journeys_clean)

    # Merge
    merged, unmatched = merge_with_stations(journeys_t, stations)

    N_FINAL = int(merged.shape[0])

    # Save tables
    # journeys_quality_summary.csv
    qsum = pd.DataFrame([{
        'N_TOTAL': N_TOTAL,
        'N_FINAL': N_FINAL,
        'N_UNMATCHED': int(unmatched.shape[0])
    }])
    save_csv(qsum, os.path.join(tables_dir, 'journeys_quality_summary.csv'))

    # top stations: build counts and merge with station metadata
    start_counts = merged.groupby('start_station_id').size().rename('trips').reset_index()
    start_counts = start_counts.merge(stations[['station_id', 'station_name', 'latitude', 'longitude', 'capacity']], left_on='start_station_id', right_on='station_id', how='left')
    start_counts['station_name'] = start_counts['station_name'].fillna('Unknown')
    start_counts = start_counts.rename(columns={'start_station_id': 'station_id'})
    start_counts = start_counts[['station_id', 'station_name', 'latitude', 'longitude', 'capacity', 'trips']].sort_values('trips', ascending=False)
    save_csv(start_counts.head(100), os.path.join(tables_dir, 'top_start_stations.csv'))

    end_counts = merged.groupby('end_station_id').size().rename('trips').reset_index()
    end_counts = end_counts.merge(stations[['station_id', 'station_name', 'latitude', 'longitude', 'capacity']], left_on='end_station_id', right_on='station_id', how='left')
    end_counts['station_name'] = end_counts['station_name'].fillna('Unknown')
    end_counts = end_counts.rename(columns={'end_station_id': 'station_id'})
    end_counts = end_counts[['station_id', 'station_name', 'latitude', 'longitude', 'capacity', 'trips']].sort_values('trips', ascending=False)
    save_csv(end_counts.head(100), os.path.join(tables_dir, 'top_end_stations.csv'))

    # Figures
    plot_duration_distribution(merged, os.path.join(figs_dir, '01_duration_distribution.png'))
    plot_trips_by_hour(merged, os.path.join(figs_dir, '02_trips_by_hour.png'))
    plot_trips_by_dayofweek(merged, os.path.join(figs_dir, '03_trips_by_dayofweek.png'))
    plot_heatmap_day_hour(merged, os.path.join(figs_dir, '04_heatmap_day_hour.png'))

    # top station plots
    plot_top_stations_bar(start_counts, os.path.join(figs_dir, '05_top_start_stations.png'), 'Top start stations', n=20)
    plot_top_stations_bar(end_counts, os.path.join(figs_dir, '06_top_end_stations.png'), 'Top end stations', n=20)

    # Summary markdown
    summary_path = os.path.join(report_dir, '01_eda_summary.md')
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write(f"# EDA Summary\nGenerated at {datetime.utcnow().isoformat()}Z\n\n")
        f.write("- N_TOTAL: {}\n".format(N_TOTAL))
        f.write("- N_FINAL: {}\n".format(N_FINAL))
        f.write("- N_UNMATCHED: {}\n".format(int(unmatched.shape[0])))
        # some key stats
        if 'duration' in merged.columns:
            f.write("- Median duration: {} sec\n".format(int(merged['duration'].median())))
            f.write("- 95th percentile duration: {} sec\n".format(int(merged['duration'].quantile(0.95))))
        if 'is_weekend' in merged.columns:
            pct_weekend = merged['is_weekend'].mean()*100 if merged['is_weekend'].dtype == 'bool' else 0
            f.write("- % trips on weekend: {:.1f}%\n".format(pct_weekend))
        # bullets observations placeholder
        f.write("\n## Observations\n")
        f.write("- voir figures dans figs/\n")

    logger.info(f"EDA outputs written to {report_dir}, {tables_dir}, {figs_dir}")


if __name__ == '__main__':
    main()
