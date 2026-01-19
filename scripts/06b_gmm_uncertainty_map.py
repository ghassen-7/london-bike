import logging
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('scripts.06b_gmm_uncertainty_map')


def find_lat_lon(df):
    lat_candidates = ['lat', 'latitude', 'y', 'station_lat', 'lat_deg']
    lon_candidates = ['lon', 'longitude', 'x', 'station_lon', 'lon_deg']
    lat_col = next((c for c in lat_candidates if c in df.columns), None)
    lon_col = next((c for c in lon_candidates if c in df.columns), None)
    return lat_col, lon_col


def main():
    root = Path(__file__).resolve().parents[1]
    out_figs = root / 'figs'
    out_outputs = root / 'outputs'
    out_figs.mkdir(parents=True, exist_ok=True)

    labels_path = out_outputs / 'gmm_labels.csv'
    resp_path = out_outputs / 'gmm_responsibilities.npy'
    stations_path = out_outputs / 'stations_enriched.csv'

    if not labels_path.exists() or not resp_path.exists() or not stations_path.exists():
        logger.error('Missing one of required files: %s, %s, %s', labels_path, resp_path, stations_path)
        return

    labels_df = pd.read_csv(labels_path, index_col=0)
    # Expect a column named 'cluster' or similar
    if 'cluster' in labels_df.columns:
        labels = labels_df['cluster'].astype(int)
    else:
        # fallback: take first non-index column
        labels = labels_df.iloc[:, 0].astype(int)

    responsibilities = np.load(resp_path)

    stations = pd.read_csv(stations_path, index_col=None)
    # Try to align lengths: if responsibilities length equals stations rows, assume same order
    if responsibilities.shape[0] == len(stations):
        stations_idx = stations.copy()
    else:
        # try to align by index from labels
        try:
            stations_idx = stations.set_index(labels_df.index)
        except Exception:
            logger.error('Could not align responsibilities with stations by shape or index')
            stations_idx = stations.copy()

    lat_col, lon_col = find_lat_lon(stations_idx)
    if lat_col is None or lon_col is None:
        logger.error('Could not find latitude/longitude columns in %s', stations_path)
        logger.info('Available columns: %s', stations_idx.columns.tolist())
        return

    # If labels index matches stations index, merge; otherwise rely on order
    try:
        merged = stations_idx.copy()
        merged['cluster'] = labels.values
    except Exception:
        merged = stations_idx.copy()
        merged['cluster'] = labels.values[:len(merged)]

    # compute prob_max and uncertainty
    if responsibilities.shape[0] == len(merged):
        prob_max = responsibilities.max(axis=1)
    else:
        # try to broadcast/truncate
        prob_max = responsibilities.max(axis=1)[:len(merged)]

    merged['prob_max'] = prob_max
    merged['uncertainty'] = 1.0 - merged['prob_max']

    # Plot
    fig_path = out_figs / '61_gmm_clusters_uncertainty_map.png'
    fig, ax = plt.subplots(figsize=(8, 8))
    cmap = plt.get_cmap('tab10')
    clusters = merged['cluster'].unique()
    sc = ax.scatter(merged[lon_col], merged[lat_col], c=merged['cluster'], cmap=cmap,
                    alpha=merged['prob_max'], s=40, edgecolors='k', linewidths=0.2)

    # Legend for clusters (colors)
    patches = []
    for i, cl in enumerate(sorted(clusters)):
        color = cmap(i % cmap.N)
        patches.append(mpatches.Patch(color=color, label=f'Cluster {int(cl)}'))
    leg1 = ax.legend(handles=patches, title='Cluster (color)', loc='upper right')
    ax.add_artist(leg1)

    # Legend for transparency/confidence
    # Create proxy scatter points with different alpha to illustrate confidence
    from matplotlib.lines import Line2D
    proxies = [Line2D([0], [0], marker='o', color='w', label='High confidence', markerfacecolor='0.2', markersize=8, alpha=1.0),
               Line2D([0], [0], marker='o', color='w', label='Medium confidence', markerfacecolor='0.5', markersize=8, alpha=0.6),
               Line2D([0], [0], marker='o', color='w', label='Low confidence', markerfacecolor='0.8', markersize=8, alpha=0.25)]
    ax.legend(handles=proxies, title='Transparency ~ confidence', loc='lower right')

    ax.set_xlabel('Longitude')
    ax.set_ylabel('Latitude')
    ax.set_title('GMM clusters with uncertainty (alpha=prob_max)')
    # Add explanatory text box
    txt = 'Color = cluster (category)\nTransparency = confidence (alpha=prob_max).\nTransparent points = uncertain.'
    fig.text(0.02, 0.02, txt, fontsize=9)
    plt.tight_layout()
    plt.savefig(fig_path, dpi=150)
    plt.close()
    logger.info('Saved uncertainty map to %s', fig_path)


if __name__ == '__main__':
    main()
