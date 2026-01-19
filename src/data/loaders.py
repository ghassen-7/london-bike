"""Fonctions de chargement des données: stations, journeys, matrice A, latents mu_z.

Cette version utilise une lecture CSV robuste qui détecte automatiquement le séparateur
et retente la lecture avec des stratégies de repli si nécessaire.
"""
from typing import Optional, Union
import os
import csv
import numpy as np
import pandas as pd
from scipy import sparse

from src.utils.logging import get_logger

logger = get_logger("src.data.loaders")


def _ensure_exists(path: str):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Fichier introuvable: {path}")


def _read_csv_robust(path: str) -> pd.DataFrame:
    """Lire un CSV avec stratégies de repli si pandas raise ParserError ou lit tout dans une seule colonne.

    Stratégies:
    - lecture normale
    - si résultat à 1 colonne -> détection du séparateur via échantillon et ré-lecture
    - détection via csv.Sniffer
    - essais explicites avec séparateurs courants (';', ',', '\t', '|') en engine='python'
    - dernier recours: parsing manuel
    """
    # Première tentative standard
    try:
        df = pd.read_csv(path)
        # Si pandas a lu tout dans une seule colonne, essayer de détecter le séparateur
        if df.shape[1] == 1:
            # Lire un petit échantillon pour compter les délimiteurs probables
            try:
                with open(path, 'r', encoding='utf-8', errors='replace') as f:
                    sample_lines = [next(f) for _ in range(10)]
                    sample = ''.join(sample_lines)
            except StopIteration:
                with open(path, 'r', encoding='utf-8', errors='replace') as f:
                    sample = f.read()
            except Exception:
                sample = ''

            candidates = [',', ';', '\t', '|']
            counts = {c: sample.count(c) for c in candidates}
            # Prioriser ';' si présent, sinon le séparateur le plus fréquent
            if counts.get(';', 0) > 0:
                best = ';'
            else:
                best = max(counts, key=counts.get)

            if counts.get(best, 0) > 0:
                try:
                    try:
                        df2 = pd.read_csv(path, sep=best, engine='python', encoding='utf-8', on_bad_lines='warn')
                    except TypeError:
                        df2 = pd.read_csv(path, sep=best, engine='python', encoding='utf-8', error_bad_lines=False)
                    logger.info(f"Detected delimiter '{best}' for {path}; re-read with sep='{best}'")
                    return df2
                except Exception as e:
                    logger.warning(f"Re-read with sep='{best}' failed for {path}: {e}")
        return df
    except pd.errors.ParserError as e:
        logger.warning(f"ParserError reading {path}: {e} — essais de repli")
    except Exception as e:
        logger.warning(f"Error reading {path}: {e} — essais de repli")

    # Try sniffing delimiter from a larger sample
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            sample = f.read(8192)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;|\t")
            delim = dialect.delimiter
        except Exception:
            delim = None

        if delim:
            try:
                return pd.read_csv(path, sep=delim, engine='python', encoding='utf-8', on_bad_lines='warn')
            except TypeError:
                return pd.read_csv(path, sep=delim, engine='python', encoding='utf-8', error_bad_lines=False)
            except Exception as e:
                logger.warning(f"Sniffer suggested delim='{delim}' but re-read failed: {e}")
    except Exception:
        pass

    # Try common separators explicitly
    for sep in [';', ',', '\t', '|']:
        try:
            try:
                return pd.read_csv(path, sep=sep, engine='python', encoding='utf-8', on_bad_lines='warn')
            except TypeError:
                return pd.read_csv(path, sep=sep, engine='python', encoding='utf-8', error_bad_lines=False)
        except Exception:
            continue

    # Last resort: manual lightweight parsing (split by comma)
    logger.warning(f"Fallback parsing (manuel) pour {path}")
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        lines = [ln.rstrip('\n') for ln in f]
    if not lines:
        return pd.DataFrame()
    header = lines[0]
    cols = header.split(',')
    rows = []
    for ln in lines[1:]:
        parts = ln.split(',')
        if len(parts) < len(cols):
            parts += [None] * (len(cols) - len(parts))
        elif len(parts) > len(cols):
            parts = parts[:len(cols)]
        rows.append(parts)
    df = pd.DataFrame(rows, columns=cols)
    logger.warning(f"Loaded {path} with manual fallback; resulting shape={df.shape}")
    return df


def _sniff_delimiter(path: str, n_lines: int = 5) -> str:
    """Retourne le séparateur le plus probable en lisant un échantillon du fichier.

    Essaie d'abord 'utf-8-sig' puis 'latin-1' si la lecture échoue. Compte les
    occurrences de delimiters communs et retourne celui avec le plus grand nombre.
    Logge le séparateur détecté.
    """
    text = None
    encodings = ['utf-8-sig', 'utf-8', 'latin-1']
    for enc in encodings:
        try:
            with open(path, 'r', encoding=enc, errors='replace') as f:
                sample_lines = []
                for _ in range(n_lines):
                    try:
                        sample_lines.append(next(f))
                    except StopIteration:
                        break
                text = ''.join(sample_lines)
            if text is not None:
                break
        except Exception:
            text = None
            continue

    if not text:
        logger.warning(f"Unable to read sample from {path} for delimiter sniffing; defaulting to ','.")
        return ','

    candidates = {';': text.count(';'), ',': text.count(','), '\t': text.count('\t'), '|': text.count('|')}
    # choose the delimiter with the highest count
    best = max(candidates, key=candidates.get)
    logger.info(f"Delimiter sniffed for {path}: '{best}' (counts: {candidates})")
    return best


def load_stations(path: str) -> pd.DataFrame:
    """Charge le fichier de stations avec détection du séparateur et validations.

    Procédure:
      - sniff pour détecter sép
      - pd.read_csv(..., sep=sniffed, engine='python', on_bad_lines='skip')
      - validation post-lecture pour éviter "faux succès" (ex: 1 colonne contenant ';')
      - si nécessaire, réessayer avec ';' ou ',',
      - si lecture valide, normaliser colonnes, convertir types, supprimer lignes sans lat/lon
      - logger résumé détaillé
    """
    _ensure_exists(path)

    sep = _sniff_delimiter(path)
    df = None
    used_sep = None
    last_exc = None

    # Try reading with detected separator using a forgiving engine
    try:
        try:
            df_try = pd.read_csv(path, sep=sep, engine='python', on_bad_lines='skip', encoding='utf-8')
        except TypeError:
            # older pandas versions
            df_try = pd.read_csv(path, sep=sep, engine='python', error_bad_lines=False, encoding='utf-8')
        df = df_try
        used_sep = sep
    except Exception as e:
        last_exc = e
        logger.warning(f"Initial read with sep='{sep}' failed: {e}")

    # Post-read validation: avoid false success where entire header is one string
    def _needs_reread(df_obj):
        if df_obj is None:
            return True
        if not isinstance(df_obj, pd.DataFrame):
            return True
        if df_obj.shape[1] == 1:
            # if the single column name contains delimiters, it's likely that pandas didn't split
            sole_col = str(df_obj.columns[0])
            if (';' in sole_col) or (',' in sole_col) or ('\t' in sole_col):
                return True
        # also if too few columns (<4) – likely wrong parsing for stations file
        if df_obj.shape[1] < 4:
            return True
        return False

    if _needs_reread(df):
        # attempt specific fallbacks in deterministic order
        for candidate in [';', ',', '\t', '|']:
            if candidate == used_sep:
                continue
            try:
                try:
                    df_try = pd.read_csv(path, sep=candidate, engine='python', on_bad_lines='skip', encoding='utf-8')
                except TypeError:
                    df_try = pd.read_csv(path, sep=candidate, engine='python', error_bad_lines=False, encoding='utf-8')
                # validate
                if not _needs_reread(df_try):
                    df = df_try
                    used_sep = candidate
                    logger.info(f"Re-read stations with sep='{candidate}' succeeded")
                    break
                else:
                    # If df_try had single column with delimiter in header, try splitting header
                    if df_try.shape[1] == 1:
                        sole_col = str(df_try.columns[0])
                        if ';' in sole_col:
                            try:
                                df_try2 = pd.read_csv(path, sep=';', engine='python', on_bad_lines='skip', encoding='utf-8')
                                if not _needs_reread(df_try2):
                                    df = df_try2
                                    used_sep = ';'
                                    logger.info("Recovered by re-reading with sep=';' based on header content")
                                    break
                            except Exception:
                                pass
                        if ',' in sole_col:
                            try:
                                df_try2 = pd.read_csv(path, sep=',', engine='python', on_bad_lines='skip', encoding='utf-8')
                                if not _needs_reread(df_try2):
                                    df = df_try2
                                    used_sep = ','
                                    logger.info("Recovered by re-reading with sep=',' based on header content")
                                    break
                            except Exception:
                                pass
            except Exception as e:
                last_exc = e
                continue

    if df is None or _needs_reread(df):
        raise RuntimeError(f"Unable to robustly parse stations CSV at {path}. Last error: {last_exc}")

    # Estimate skipped/malformed lines (approx): total lines - header - dataframe rows
    try:
        total_lines = 0
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            for _ in f:
                total_lines += 1
        skipped_est = max(0, total_lines - (df.shape[0] + 1))
    except Exception:
        skipped_est = None

    logger.info(f"Stations loaded from {path} using sep='{used_sep}'; shape={df.shape} columns={list(df.columns)[:20]}")
    if skipped_est is not None and skipped_est > 0:
        logger.info(f"Estimated skipped/malformed lines: {skipped_est}")
        logger.info("Certaines lignes mal formées ont été ignorées afin de garantir la qualité des analyses réseau.")

    # --- Normalisation des colonnes en snake_case attendues ---
    orig_cols = list(df.columns)
    cols_lower_map = {c.lower().strip(): c for c in orig_cols}

    col_map_candidates = {
        'station_id': ['station id', 'station_id', 'id', 'stationid', 'station id '],
        'capacity': ['capacity', 'capacité', 'cap'],
        'latitude': ['latitude', 'lat'],
        'longitude': ['longitude', 'lon', 'lng'],
        'station_name': ['station name', 'name', 'station']
    }

    rename_map = {}
    for desired, variants in col_map_candidates.items():
        found = None
        for v in variants:
            vl = v.lower().strip()
            if vl in cols_lower_map:
                found = cols_lower_map[vl]
                break
        if found:
            rename_map[found] = desired

    # Fallback heuristics
    if 'station_id' not in rename_map.values():
        for orig in orig_cols:
            low = orig.lower()
            if 'station' in low and 'id' in low:
                rename_map[orig] = 'station_id'
                break

    if rename_map:
        df = df.rename(columns=rename_map)

    for col in ['station_id', 'capacity', 'latitude', 'longitude', 'station_name']:
        if col not in df.columns:
            df[col] = pd.NA

    # Convert numeric types
    df['capacity'] = pd.to_numeric(df['capacity'], errors='coerce')
    df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce')
    df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce')

    # Drop rows with missing lat/lon
    before = df.shape[0]
    df = df.dropna(subset=['latitude', 'longitude'])
    after = df.shape[0]
    dropped = before - after
    logger.info(f"Dropped {dropped} rows from stations because latitude/longitude missing or invalid")

    logger.info(f"Final stations shape after cleaning: {df.shape} (used_sep='{used_sep}', dropped={dropped}, skipped_est={skipped_est})")
    return df


def load_journeys(path: str) -> pd.DataFrame:
    """Charge le fichier de trajets en DataFrame.

    Utilise une lecture robuste qui tente plusieurs stratégies en cas d'erreur de parsing.
    """
    _ensure_exists(path)
    df = _read_csv_robust(path)
    logger.info(f"Journeys loaded from {path} shape={df.shape} columns={list(df.columns)[:20]}")
    return df


def load_A(path_npy: str, path_npz: Optional[str] = None) -> Union[sparse.csr_matrix, np.ndarray]:
    """Charge la matrice A.

    Priorité: npy. Fallback: npz.
    Retourne une scipy.sparse.csr_matrix si possible (conversion depuis numpy.ndarray).
    """
    # Try npy
    if path_npy and os.path.exists(path_npy):
        try:
            arr = np.load(path_npy, allow_pickle=False)
        except Exception as e:
            logger.exception(f"Erreur lecture {path_npy}: {e}")
            raise
        if isinstance(arr, np.ndarray):
            # Convertir en CSR pour économie mémoire / opérations graphes
            mat = sparse.csr_matrix(arr)
            logger.info(f"Loaded A from {path_npy} as ndarray -> converted to CSR shape={mat.shape}")
            return mat
        # If the saved object is already sparse (rare), try to return it
        if sparse.issparse(arr):
            logger.info(f"Loaded A from {path_npy} as sparse matrix shape={arr.shape}")
            return arr

    # Try npz
    if path_npz and os.path.exists(path_npz):
        try:
            data = np.load(path_npz, allow_pickle=False)
        except Exception as e:
            logger.exception(f"Erreur lecture {path_npz}: {e}")
            raise
        # If the npz contains CSR components
        files = getattr(data, 'files', [])
        if set(['data', 'indices', 'indptr', 'shape']).issubset(files):
            mat = sparse.csr_matrix((data['data'], data['indices'], data['indptr']), shape=tuple(data['shape']))
            logger.info(f"Loaded A from {path_npz} as CSR using components shape={mat.shape}")
            return mat
        # Else try first array inside
        for key in files:
            arr = data[key]
            if isinstance(arr, np.ndarray):
                mat = sparse.csr_matrix(arr)
                logger.info(f"Loaded A from {path_npz}/{key} -> converted to CSR shape={mat.shape}")
                return mat

    raise FileNotFoundError(f"A matrix not found at {path_npy} or {path_npz}")


def load_mu_z(path: str) -> np.ndarray:
    """Charge les latents mu_z en numpy array."""
    _ensure_exists(path)
    arr = np.load(path, allow_pickle=False)
    if not isinstance(arr, np.ndarray):
        arr = np.array(arr)
    logger.info(f"Loaded mu_z from {path} shape={arr.shape}")
    return arr
