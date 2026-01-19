import logging
import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sys
from pathlib import Path as _Path

# Ensure project root is on sys.path so `src` package is importable when running scripts directly
_PROJECT_ROOT = _Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_PROJECT_ROOT))

from src.models.gmm_clustering import evaluate_gmm_k, run_gmm

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('scripts.06_gmm_clustering')


def main():
    root = Path(__file__).resolve().parents[1]
    out_reports = root / 'reports'
    out_figs = root / 'figs'
    out_outputs = root / 'outputs'
    out_reports.mkdir(parents=True, exist_ok=True)
    out_figs.mkdir(parents=True, exist_ok=True)
    out_outputs.mkdir(parents=True, exist_ok=True)

    # Load data
    Z_path = out_outputs / 'Z_svd.npy'
    stations_path = out_outputs / 'stations_enriched.csv'
    if not Z_path.exists():
        logger.error('Missing %s', Z_path)
        return
    Z = np.load(Z_path)
    logger.info('Loaded embedding: %s', Z.shape)

    # Evaluate range of k
    k_range = list(range(1, 7))
    logger.info('Evaluating k in %s', k_range)
    metrics_df = evaluate_gmm_k(Z, k_range, covariance_type='full', random_state=42)
    metrics_csv = out_reports / '06_gmm_metrics.csv'
    metrics_df.to_csv(metrics_csv, index=False)
    logger.info('Saved metrics to %s', metrics_csv)

    # Plot BIC and AIC
    fig_path = out_figs / '60_gmm_bic_aic.png'
    plt.figure(figsize=(6, 4))
    plt.plot(metrics_df['k'], metrics_df['BIC'], marker='o', label='BIC')
    plt.plot(metrics_df['k'], metrics_df['AIC'], marker='o', label='AIC')
    plt.xticks(metrics_df['k'])
    plt.xlabel('k')
    plt.ylabel('Score')
    plt.title('GMM BIC and AIC vs k')
    plt.legend()
    plt.tight_layout()
    plt.savefig(fig_path)
    plt.close()
    logger.info('Saved BIC/AIC plot to %s', fig_path)

    # Select k by min BIC
    k_opt = int(metrics_df.loc[metrics_df['BIC'].idxmin(), 'k'])
    logger.info('Selected k (min BIC): %s', k_opt)

    # Fit final GMM
    logger.info('Fitting final GMM with k=%s', k_opt)
    labels, responsibilities, log_likelihood = run_gmm(Z, k_opt, covariance_type='full', random_state=42)
    logger.info('Final log_likelihood=%.4f', log_likelihood)

    # Save labels
    labels_df = pd.DataFrame({'cluster': labels})
    labels_out = out_outputs / 'gmm_labels.csv'
    labels_df.to_csv(labels_out, index_label='index')
    logger.info('Saved labels to %s', labels_out)

    # Save responsibilities
    resp_out = out_outputs / 'gmm_responsibilities.npy'
    np.save(resp_out, responsibilities)
    logger.info('Saved responsibilities to %s', resp_out)


if __name__ == '__main__':
    main()
