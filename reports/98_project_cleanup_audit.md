# Audit de ménage — projet minimaliste (avant rendu)

But : supprimer le bruit et garder **uniquement** ce qui est nécessaire pour (i) reproduire les résultats finaux, (ii) justifier les messages du rapport, (iii) être lisible par un correcteur.

Contrainte respectée : **aucune nouvelle analyse**, aucune “feature”, uniquement tri/épuration.

---

## A) Tableau de nettoyage (GARDER / SUPPRIMER / FUSIONNER)

### scripts/

| Fichier | Statut | Diagnostic | Justification (brutale) | Action proposée |
|---|---|---:|---|---|
| `scripts/00_sanity_check.py` | GARDER (optionnel) | REDONDANT | Utile pour debug/QA, mais ne produit pas de résultat final exploité par le rapport. | Garder comme check rapide, sinon déplacer en `scripts/_dev/`.
| `scripts/01_eda_q1.py` | GARDER (à épurer) | ESSENTIEL | Génère les figures EDA réellement utilisées (01–06) et les tables top stations dans `reports/tables/`. | Supprimer les blocs non utilisés (distance↔durée, capacité↔usage, long-tail) et les fichiers “attendus”.
| `scripts/02_connectivity_analysis.py` | GARDER (à épurer) | ESSENTIEL | Produit `outputs/A_data.npz`, `outputs/station_index_mapping.csv` + figures 20–21. C’est le cœur réseau. | Retirer `add_time_features` (inutile ici) et la comparaison avec `A_npy.npy` si non requise par consigne.
| `scripts/02b_build_stations_enriched.py` | GARDER | ESSENTIEL | Aligne stations sur l’index matrice (requis par cartes et join index→station). | Garder, mais choisir **un seul format** de sortie (CSV ou Parquet).
| `scripts/03_graph_visualization.py` | GARDER (partiel) | ESSENTIEL* | Nécessaire si la figure géographique 30 est dans le rendu. | Garder la figure 30 ; rendre la figure 32 optionnelle/annexe.
| `scripts/04_dimensionality_reduction.py` | GARDER | ESSENTIEL | Produit `outputs/Z_svd.npy`, `Z_svd_metadata.json`, figure 40, table variance. | Garder tel quel (OK).
| `scripts/05_clustering_kmeans.py` | GARDER | ESSENTIEL | Produit métriques + labels + figures 50–52. | Garder ; ne pas sur-multiplier les sorties.
| `scripts/06_gmm_clustering.py` | GARDER (si GMM au rendu) | ESSENTIEL* | Requis seulement si le rendu exige GMM + incertitude. | Garder si le rapport conserve GMM, sinon SUPPRIMER.
| `scripts/06b_gmm_uncertainty_map.py` | GARDER (si GMM au rendu) | ESSENTIEL* | Sert uniquement à produire la figure 61. | Garder si figure 61 est utilisée, sinon SUPPRIMER.
| `scripts/99_dataset_span.py` | SUPPRIMER | INUTILE | Script ponctuel (meta-rapport), hors pipeline de reproduction. | Supprimer.


test : ESSENTIEL* = essentiel uniquement si ces figures/sections restent dans le rapport final.

---

### src/

| Fichier | Statut | Diagnostic | Justification (brutale) | Action proposée |
|---|---|---:|---|---|
| `src/data/loaders.py` | GARDER (simplifier) | ESSENTIEL | Point unique de chargement. Mais code “robust parsing” redondant (2 stratégies + fallback manuel). | Garder **1 seule stratégie** (sniff + fallback ; ou directement `sep=';'` pour journeys). Retirer `load_mu_z` si on supprime `00_sanity_check.py`.
| `src/features/eda_features.py` | GARDER (épurer) | ESSENTIEL | Nettoyage + merge utilisés par scripts 01/02. | Supprimer `s_renamed` (variable morte). Si on supprime distance↔durée, `compute_haversine_distance` devient supprimable.
| `src/viz/eda_plots.py` | GARDER (épurer) | REDONDANT | Plusieurs plots non utilisés dans le rapport (capacité↔usage, distance↔durée). | Garder uniquement les fonctions appelées par la version “minimal EDA” (01–06 + heatmap).
| `src/graph/connectivity.py` | GARDER (épurer) | ESSENTIEL | Matrice A + degrés + hubs. | Supprimer fonctions non appelées : `symmetrize_matrix`, `normalize_rows`.
| `src/graph/graph_viz.py` | GARDER | ESSENTIEL | Utilisé par script 03 et 05 (bounds). | OK.
| `src/models/dimensionality_reduction.py` | GARDER | ESSENTIEL | Utilisé par script 04. | OK.
| `src/models/clustering.py` | GARDER | ESSENTIEL | Utilisé par script 05. | OK.
| `src/models/gmm_clustering.py` | GARDER (si GMM) | ESSENTIEL* | Utilisé par script 06. | OK (sinon supprimer).
| `src/utils/config.py` | GARDER | ESSENTIEL | Centralise chemins. | OK.
| `src/utils/logging.py` | GARDER | ESSENTIEL | Logging minimal. | OK.
| `src/utils/paths.py` | GARDER | ESSENTIEL | mkdir_p. | OK.

---

### outputs/

| Fichier | Statut | Justification |
|---|---|---|
| `outputs/A_data.npz` | GARDER | Matrice A reconstruite : base graphe + SVD.
| `outputs/station_index_mapping.csv` | GARDER | Requis pour fabriquer `stations_enriched` aligné à A/Z.
| `outputs/stations_enriched.csv` | GARDER | Requis par figures carto (03/05/06b).
| `outputs/stations_enriched.parquet` | SUPPRIMER | Doublon (même info que CSV). Garder 1 seul format.
| `outputs/Z_svd.npy` | GARDER | Entrée clustering.
| `outputs/Z_svd_metadata.json` | GARDER (optionnel) | Justification/reproductibilité ; utile mais non strictement nécessaire.
| `outputs/kmeans_labels.csv` | GARDER | Résultat final K-means.
| `outputs/gmm_labels.csv` | GARDER* | Résultat final GMM (si retenu).
| `outputs/gmm_responsibilities.npy` | GARDER* | Requis pour carte d’incertitude (si retenue).
| `outputs/top_hubs_in_degree.csv` | SUPPRIMER | Intermédiaire non consommé (recalculable depuis A).
| `outputs/top_hubs_out_degree.csv` | SUPPRIMER | Intermédiaire non consommé (recalculable depuis A).
| `outputs/GRAPH_ANALYSIS_GUIDE.md` | SUPPRIMER/DEPLACER | Doc dev, pas un résultat ; à déplacer dans `reports/` si besoin.
| `outputs/STATIONS_ENRICHED_README.md` | SUPPRIMER/DEPLACER | Doc dev ; à déplacer dans `reports/`.

---

### figs/

| Figure | Statut | Diagnostic | Justification |
|---|---|---:|---|
| `figs/01_duration_distribution.png` | GARDER | ESSENTIEL | Utilisée.
| `figs/02_trips_by_hour.png` | OPTIONNEL | REDONDANT | Redondant avec heatmap 04.
| `figs/03_trips_by_dayofweek.png` | OPTIONNEL | REDONDANT | Redondant avec heatmap 04.
| `figs/04_heatmap_day_hour.png` | GARDER | ESSENTIEL | Synthèse temporelle la plus informative.
| `figs/05_top_start_stations.png` | GARDER | ESSENTIEL | Utilisée.
| `figs/06_top_end_stations.png` | GARDER | ESSENTIEL | Utilisée.
| `figs/07_capacity_vs_usage.png` | SUPPRIMER | INUTILE | Non utilisée pour interprétation finale.
| `figs/07_distance_vs_duration.png` | SUPPRIMER | INUTILE | Non utilisée ; analyse faible.
| `figs/20_A_weight_distribution.png` | GARDER | ESSENTIEL | Utilisée.
| `figs/21_A_degree_distribution.png` | GARDER | ESSENTIEL | Utilisée.
| `figs/30_graph_geo_top_edges.png` | GARDER | ESSENTIEL* | À garder si rendu demande spatialisation.
| `figs/32_A_submatrix_top100.png` | SUPPRIMER/ANNEXE | FAIBLE | Illustratif, peu lisible, peu interprétable dans un rendu court.
| `figs/40_svd_explained_variance.png` | GARDER | ESSENTIEL | Utilisée.
| `figs/50_kmeans_elbow.png` | OPTIONNEL | REDONDANT | Moins probant que silhouette (51) si on ne discute pas finement l’inertie.
| `figs/51_kmeans_silhouette.png` | GARDER | ESSENTIEL | Utilisée.
| `figs/52_kmeans_clusters_map.png` | GARDER | ESSENTIEL | Utilisée.
| `figs/60_gmm_bic_aic.png` | GARDER* | ESSENTIEL* | Seulement si GMM est au rendu.
| `figs/61_gmm_clusters_uncertainty_map.png` | GARDER* | ESSENTIEL* | Seulement si GMM est au rendu.

---

## 5) Répétitions logiques (à corriger / éliminer)

- **Chargements + nettoyage répétés** : scripts 01 et 02 chargent et nettoient journeys. OK, mais dans 02, `add_time_features` est inutile (connectivité ne dépend pas du temps).
- **Analyses EDA parallèles non exploitées** : distance↔durée, capacité↔usage, long-tail -> outputs/figures non utilisées.
- **Sorties en double format** : `stations_enriched.csv` vs `stations_enriched.parquet`.
- **Docs dans outputs/** : les `.md` dans `outputs/` brouillent la lecture (les outputs doivent être des artefacts).

---

## B) Arborescence finale proposée (épurée)

```
projet/
  report.md
  journeys.csv
  stations.csv
  src/
    data/loaders.py
    features/eda_features.py
    graph/connectivity.py
    graph/graph_viz.py
    models/dimensionality_reduction.py
    models/clustering.py
    models/gmm_clustering.py          # si GMM retenu
    utils/config.py
    utils/logging.py
    utils/paths.py
    viz/eda_plots.py
  scripts/
    01_eda.py                         # version épurée de 01_eda_q1.py
    02_build_A.py                     # version épurée de 02_connectivity_analysis.py
    02b_stations_enriched.py
    03_geo_graph.py                   # optionnel si figure 30
    04_svd.py
    05_kmeans.py
    06_gmm.py                         # optionnel
    06b_gmm_uncertainty.py            # optionnel
  outputs/
    A_data.npz
    station_index_mapping.csv
    stations_enriched.csv
    Z_svd.npy
    Z_svd_metadata.json               # optionnel
    kmeans_labels.csv
    gmm_labels.csv                    # optionnel
    gmm_responsibilities.npy          # optionnel
  figs/
    01_duration_distribution.png
    04_heatmap_day_hour.png
    05_top_start_stations.png
    06_top_end_stations.png
    20_A_weight_distribution.png
    21_A_degree_distribution.png
    30_graph_geo_top_edges.png        # optionnel
    40_svd_explained_variance.png
    51_kmeans_silhouette.png
    52_kmeans_clusters_map.png
    60_gmm_bic_aic.png                # optionnel
    61_gmm_clusters_uncertainty_map.png  # optionnel
  reports/
    00_sanity_check.txt               # optionnel
    01_eda_summary.md                 # optionnel
    04_svd_variance.csv
    05_kmeans_metrics.csv
    06_gmm_metrics.csv                # optionnel
    tables/
      journeys_quality_summary.csv
      top_start_stations.csv
      top_end_stations.csv
```

Note : les renommages `01_eda.py` etc sont une **proposition** (clarté), mais impliquent de renommer fichiers et de mettre à jour la doc/pipeline.

---

## C) Pipeline final officiel (ordre d’exécution)

### Pipeline minimal (sans GMM)
1. `python scripts/01_eda_q1.py`
2. `python scripts/02_connectivity_analysis.py`
3. `python scripts/02b_build_stations_enriched.py`
4. `python scripts/03_graph_visualization.py` *(si figure 30 conservée)*
5. `python scripts/04_dimensionality_reduction.py`
6. `python scripts/05_clustering_kmeans.py`

### Pipeline complet (avec GMM)
7. `python scripts/06_gmm_clustering.py`
8. `python scripts/06b_gmm_uncertainty_map.py`

---

## Actions de ménage recommandées (sans casser la reproduction)

1) Épurer `scripts/01_eda_q1.py` pour ne produire que figures/tables réellement utilisées.
2) Épurer `scripts/02_connectivity_analysis.py` : enlever `add_time_features` et la comparaison `A_npy` si non demandée.
3) Supprimer duplicats : `outputs/stations_enriched.parquet`, `outputs/top_hubs_*.csv`, figures 07*, 32.
4) Déplacer docs `outputs/*.md` vers `reports/` (ou les supprimer).

### Nettoyage physique (script)

Pour supprimer les artefacts devenus inutiles (sans toucher au pipeline), utiliser :

- Dry-run : `python scripts/98_cleanup_artifacts.py`
- Suppression : `python scripts/98_cleanup_artifacts.py --apply`

Fin.
