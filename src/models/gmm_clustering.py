import numpy as np
import pandas as pd
from sklearn.mixture import GaussianMixture


def run_gmm(Z, k, covariance_type='full', random_state=42):
    """Fit a GaussianMixture and return labels, responsibilities, log_likelihood.

    Parameters
    - Z: array-like (n_samples, n_features)
    - k: int, number of components
    - covariance_type: str
    - random_state: int

    Returns
    - labels: array (n_samples,)
    - responsibilities: array (n_samples, k)
    - log_likelihood: float (total log-likelihood)
    """
    gm = GaussianMixture(n_components=k, covariance_type=covariance_type, random_state=random_state)
    gm.fit(Z)
    labels = gm.predict(Z)
    responsibilities = gm.predict_proba(Z)
    # gm.score returns average log-likelihood per sample
    log_likelihood = gm.score(Z) * Z.shape[0]
    return labels, responsibilities, float(log_likelihood)


def evaluate_gmm_k(Z, k_range, covariance_type='full', random_state=42):
    """Evaluate GMMs for a range of k and return DataFrame with k, BIC, AIC, log_likelihood.

    Parameters
    - Z: array-like
    - k_range: iterable of ints
    - covariance_type: str
    - random_state: int
    """
    rows = []
    for k in k_range:
        gm = GaussianMixture(n_components=k, covariance_type=covariance_type, random_state=random_state)
        gm.fit(Z)
        bic = gm.bic(Z)
        aic = gm.aic(Z)
        log_likelihood = gm.score(Z) * Z.shape[0]
        rows.append({'k': int(k), 'BIC': float(bic), 'AIC': float(aic), 'log_likelihood': float(log_likelihood)})
    df = pd.DataFrame(rows)
    return df
