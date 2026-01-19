# Analyse de Graphe - Scripts 02 & 02b

## Vue d'ensemble

Ces deux scripts construisent et analysent la **matrice de connectivité station → station** à partir des trajets, et créent une table de stations enrichie alignée avec cette matrice.

### Architecture

```
journeys (nettoyés) + stations
    ↓
scripts/02_connectivity_analysis.py
    ├→ build_connectivity_matrix()
    ├→ A_data (778×778 CSR sparse)
    ├→ outputs/A_data.npz
    ├→ outputs/station_index_mapping.csv
    └→ outputs/station_*_degree.csv
    
    ↓
scripts/02b_build_stations_enriched.py
    ├→ merge(stations, mapping)
    ├→ handle 7 missing stations
    └→ outputs/stations_enriched.csv (778 rows)
```

## Script 02: Connectivity Analysis

**Fichier:** `scripts/02_connectivity_analysis.py`

**Objectif:**
- Construire la matrice A[i,j] = nombre de trajets de station i vers j
- Comparer avec la matrice fournie (A_npy.npy)
- Effectuer analyse exploratoire (degrés, hubs, distribution)

**Entrées:**
- `journeys.csv` (nettoyé par script 01)
- `stations.csv`
- `A_npy.npy` (référence, optionnel)

**Sorties:**

| Fichier | Description |
|---------|-------------|
| `outputs/A_data.npz` | Matrice CSR 778×778 compressée |
| `outputs/station_index_mapping.csv` | station_id ↔ matrix_index (780 rows) |
| `outputs/top_hubs_out_degree.csv` | Top 20 stations par degré sortant |
| `outputs/top_hubs_in_degree.csv` | Top 20 stations par degré entrant |
| `reports/02_connectivity_comparison.md` | Comparaison A_data vs A_npy |
| `figs/20_A_weight_distribution.png` | Histogram poids (log scale) |
| `figs/21_A_degree_distribution.png` | In/Out degree distribution |

**Statistiques clés:**
- Dimensions: 778 stations
- Total arêtes (nnz): ~100k (approx)
- Sparsité: ~99.8% (graphe très sparse)
- Total de trajets: ~1M (somme des poids)

## Script 02b: Build Enriched Stations

**Fichier:** `scripts/02b_build_stations_enriched.py`

**Objectif:**
- Créer une table unique stations_enriched alignée sur le mapping A_data
- Gérer les 7 stations manquantes de stations.csv

**Entrées:**
- `stations.csv` (773 stations)
- `outputs/station_index_mapping.csv` (778 stations)

**Sorties:**

| Fichier | Description |
|---------|-------------|
| `outputs/stations_enriched.csv` | **Table principale (778 rows)** |
| `outputs/stations_enriched.parquet` | Format Parquet compressé (plus rapide) |

**Structure de stations_enriched:**

```
station_id | index | capacity | latitude | longitude | station_name
1          | 0     | 19       | 51.529   | -0.110    | River Street, Clerkenwell
...
147        | 141   | 0        | NaN      | NaN       | Unknown  ← manquante
```

**Gestion des valeurs manquantes:**
- Capacity: 0 (capacité inconnue)
- Latitude/Longitude: NaN (coordinates inconnues)
- Station_name: "Unknown"

**Stations manquantes (7):**
- IDs: 147, 201, 300, 461, 565, 705, 783
- Ces stations apparaissent dans journeys mais ne sont pas dans stations.csv
- Hypothèse: stations décommissionnées ou créées après la collecte des données

## Utilisation

### Exécution séquencielle

```bash
# Étape 1: Analyser la connectivité
python scripts/02_connectivity_analysis.py

# Étape 2: Construire stations enrichies
python scripts/02b_build_stations_enriched.py
```

### Charger les données générées

```python
import pandas as pd
import scipy.sparse as sp
import numpy as np

# Charger la matrice de connectivité
A = sp.load_npz('outputs/A_data.npz')  # 778×778 CSR
print(f"Matrix shape: {A.shape}, nnz: {A.nnz}")

# Charger les stations enrichies
stations = pd.read_csv('outputs/stations_enriched.csv')
print(f"Stations: {len(stations)} rows")

# Mapping station_id → index
mapping = pd.read_csv('outputs/station_index_mapping.csv')

# Accéder à un index matrice
idx = 50
station = stations[stations['index'] == idx].iloc[0]
print(f"Station {idx}: {station['station_name']}")

# Degré sortant de la station
out_degree = A[idx].sum()
print(f"Out-degree: {out_degree}")
```

### Analyse des hubs

```python
# Top 20 by out-degree
top_out = pd.read_csv('outputs/top_hubs_out_degree.csv')
print(top_out[['rank', 'station_id', 'value']].head(10))

# Top 20 by in-degree
top_in = pd.read_csv('outputs/top_hubs_in_degree.csv')
```

## Points clés

### Alignement des indices

⚠️ **Important:** Ne pas confondre `station_id` et `index`
- **station_id**: ID original de la station (1-783, quelques gaps)
- **index**: Index dans la matrice A (0-777, continu)

```python
# Mauvais
A[147]  # ← C'est un index, pas un station_id!

# Correct
sid = 147
idx = mapping[mapping['station_id'] == sid]['matrix_index'].values[0]
A[idx]  # ← Utiliser l'index matrice
```

### Stations manquantes

Les 7 stations manquantes sont gérées avec des valeurs par défaut:
```python
missing = stations[stations['capacity'] == 0]  # Heuristique simple
print(f"Possibly missing: {missing}")
```

Meilleur check:
```python
missing = stations[stations['latitude'].isna()]
print(f"Stations avec coords inconnues: {len(missing)}")
```

### Validation

```python
# Vérifier l'alignement
assert len(stations) == A.shape[0], "Mismatch stations vs A"
assert all(stations['index'] == range(len(stations))), "Index not sequential"
```

## Performance

| Opération | Temps (approx) |
|-----------|---|
| Load journeys + clean | ~2s |
| Build connectivity matrix | ~5s |
| Save A.npz | ~1s |
| Build enriched stations | ~1s |
| **Total** | **~9s** |

## Dépendances

```python
import pandas as pd
import numpy as np
from scipy import sparse
import matplotlib.pyplot as plt
```

- scipy.sparse: CSR format pour matrices creuses
- matplotlib: Visualisations (histogrammes)
- pandas: Table manipulations

## Dépannage

### Q: Pourquoi 778 stations et non 773?
**R:** 5 stations supplémentaires découvertes dans les données de trajets.

### Q: Certaines stations ont latitude=NaN. Comment les utiliser?
**R:** 
- Ne pas utiliser pour calculs géométriques
- Utiliser leur index matrice pour A[idx]
- À investiguer: pourquoi ces stations manquent-elles?

### Q: Puis-je modifier les valeurs par défaut des manquantes?
**R:** Oui, éditer script 02b à la section "Fill missing values"

## Fichiers générés

```
outputs/
├── A_data.npz                      ← Matrice principale
├── station_index_mapping.csv       ← Mapping station_id↔index
├── stations_enriched.csv           ← Table stations (778 rows)
├── stations_enriched.parquet       ← Même, format rapide
├── top_hubs_out_degree.csv         ← Top hubs
├── top_hubs_in_degree.csv
├── STATIONS_ENRICHED_README.md     ← Documentation
└── ...

reports/
└── 02_connectivity_comparison.md   ← Rapport comparaison

figs/
├── 20_A_weight_distribution.png
└── 21_A_degree_distribution.png
```

---

**Dernière mise à jour:** 2026-01-19
