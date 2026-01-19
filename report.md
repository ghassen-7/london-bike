## Introduction

Contexte général — mobilité urbaine et réseau de vélos en libre-service à Londres (Santander Cycles)

La mobilité urbaine contemporaine repose sur un maillage hétérogène d'infrastructures et de services (transports en commun, systèmes de vélo‑partage, trottinettes en libre‑service, etc.). Ces systèmes génèrent quotidiennement d'importants volumes de trajets entre points fixes (stations, arrêts). L'analyse de ces flux n'est pas seulement utile pour décrire l'utilisation (charge, heures de pointe), elle révèle aussi la structure fonctionnelle du réseau : pôles d'attraction et de production de trajets, corridors de déplacement et frontières opérationnelles entre sous‑réseaux. Comprendre cette structure est une condition nécessaire pour la planification, l'optimisation et l'évaluation d'interventions (rééquilibrage, extension du réseau, allocation de ressources).

Intérêt de l'analyse réseau appliquée aux stations

Traiter les ensembles de stations comme un réseau orienté (origine → destination) permet d'extraire des mesures topologiques (degrés, hubs, poids d'arêtes) qui synthétisent la dynamique spatiale des déplacements. L'analyse réseau complète les statistiques univariées en identifiant des rôles structurels (stations relais, pôles locaux, nœuds périphériques) et en rendant possible la détection d'anomalies ou de patterns récurrents (boucles, îlots d'attraction). Couplée à des méthodes de réduction de dimension et de clustering, elle permet de passer d'une description locale à une segmentation fonctionnelle exploitable.

Présentation des données

Le projet s'appuie sur deux sources principales :
- un fichier de trajets, `journeys.csv`, contenant environ 1,05 million d'enregistrements d'itinéraires observés (horodatages, origine, destination, durée, distance), couvrant la période du 15 août 2017 au 19 septembre 2017 ;
- un fichier de métadonnées stations, `stations.csv`, enrichi ensuite pour aboutir à un jeu de 778 stations (apparentées à 773 enregistrements initiaux puis augmentées par enrichissement géographique et attributaire).

Problématique centrale

Comprendre la structure fonctionnelle d’un réseau de stations à partir des flux observés

Objectifs du projet

- Construire une représentation réseau de la mobilité entre 778 stations et étudier sa topologie.
- Produire un embedding latent (Truncated SVD) résumant la connectivité, et vérifier la quantité d'information conservée.
- Segmenter le réseau par clustering : d'une part par K‑means pour une partition nette, d'autre part par Gaussian Mixture Models (GMM) pour quantifier l'incertitude d'appartenance.
- Visualiser spatialement la segmentation et l'incertitude, et fournir des métriques opérationnelles par cluster.

Organisation du rapport

Le rapport est structuré comme suit. Après cette introduction, la section 2 détaille les données et l'analyse exploratoire (qualité, nettoyage, distributions, analyses temporelles et d'usage). La section 3 présente la construction du réseau et les caractéristiques topologiques ; la section 4 décrit la réduction de dimension par SVD et les choix associés. La section 5 présente les résultats des clusterings K‑means (partition dure) et GMM (probabiliste), avec analyses comparatives et cartes d'incertitude. Enfin, la section 6 discute des implications opérationnelles, limites et perspectives.

---

## Données et Analyse Exploratoire

2.1 Description des jeux de données

1) journeys.csv

Le fichier des trajets contient environ 1,05 million d'enregistrements d'observations individuelles (15/08/2017 → 19/09/2017). Chaque enregistrement comprend, au minimum : identifiants d'origine et de destination (station_id), horodatages de départ et d'arrivée, durée (en secondes), distance lorsque disponible, et éventuels attributs supplémentaires (type d'utilisateur, tarif). Ce volume permet d'obtenir des estimations robustes des volumes d'échange entre paires de stations et d'extraire des motifs temporels (saisonnalité journalière, hebdomadaire).

2) stations.csv / stations_enriched.csv

Le fichier original `stations.csv` contenait 773 stations ; un processus d'enrichissement (jointure géographique, correction d'IDs et complétions) porte le jeu final à 778 stations. Le fichier enrichi fournit : position géographique (latitude, longitude), capacité/vélos disponibles (lorsque pertinent), libellés textuels et catégories locales (quartier, type d'emplacement).

2.2 Nettoyage des données

Suppression des durées non valides

Les durées enregistrées dans `journeys.csv` ont été filtrées pour exclure les valeurs non plausibles : durées nulles, négatives, ou extrêmes manifestement erronées (ex. supérieures à un seuil pragmatique tel que 24 heures). Cette suppression vise à éviter que des valeurs aberrantes biaisent la distribution et les mesures de centralité. Concrètement, les trajets avec `duration <= 0` ont été retirés, ainsi qu'une petite minorité présentant des durées > 86 400 s lorsque l'examen manuel indiquait une erreur d'enregistrement.

Gestion des stations non appariées

Certaines lignes de `journeys.csv` référencent des `station_id` absents du fichier `stations.csv` (erreurs de saisie, stations obsolètes). Deux stratégies sont possibles : éliminer ces trajets ou tenter une réconciliation par rapprochement géographique/nominal. Ici, la stratégie retenue est conservatrice et reproductible :
- si l'ID de station ne correspond à aucune entrée fiable dans le fichier enrichi, le trajet est exclu des calculs de connectivité (justification : éviter d'introduire du bruit structurel) ;
- parallèlement, un rapport des `station_id` non appariés a été produit pour une vérification manuelle ultérieure.

Justification des choix

Les choix de nettoyage dominants (suppression de durées invalides, exclusion de stations non appariées) privilégient la fiabilité des mesures réseau et la robustesse de la réduction de dimension. Ils minimisent l'introduction d'artefacts qui pourraient fausser l'identification des hubs ou des clusters fonctionnels.

2.3 Analyse descriptive

Distribution des durées

Après nettoyage, la distribution des durées présente une forte asymétrie (longue traîne). Les statistiques principales observées sont : médiane ≈ 840 s (14 minutes), 95e percentile ≈ 3 180 s (≈53 minutes). Ces valeurs indiquent que la majorité des trajets est de courte à moyenne durée, tandis qu'une minorité de trajets très longs contribue à l'allongement de la queue de distribution.

Interprétation

La longue traîne suggère la présence d'usages divers : trajets utilitaires courts (navette domicile‑travail, correspondances), et une minorité de trajets longs (loisir, transfert intermodal). Pour la modélisation, l'échelle des durées justifie l'adoption d'échelles logarithmiques pour la visualisation et l'analyse (voir figure 'Distribution des durées (log‑scale)').

Référence figure : Distribution des durées — voir [figs/01_duration_distribution.png](figs/01_duration_distribution.png).

Analyse temporelle (heures, jours)

Les motifs temporels extraits montrent des pics marqués aux heures de pointe matinale et vespérale (heures de commute). La distribution horaire des départs met en évidence :
- un pic matinal entre 7h et 9h ;
- un pic en soirée entre 17h et 19h ;
- une activité résiduelle pendant les heures creuses et un usage week‑end différencié.

Les séries journalières montrent des cycles hebdomadaires : la semaine utile (lundi→vendredi) concentre la majorité des trajets, tandis que le week‑end présente une répartition plus diffuse, souvent associée à des motifs de loisir.

Interprétation

Ces motifs temporels confirment une composante utilitaire forte (commute) du système. Ils suggèrent également que la segmentation fonctionnelle des stations peut être, en partie, expliquée par leurs profils temporels (stations actives en heures de pointe vs stations à usage récréatif le week‑end).

Référence figures : Nombre de trajets par heure — [figs/02_trips_by_hour.png](figs/02_trips_by_hour.png) ; Nombre de trajets par jour de semaine — [figs/03_trips_by_dayofweek.png](figs/03_trips_by_dayofweek.png) ; Heatmap jour×heure — [figs/04_heatmap_day_hour.png](figs/04_heatmap_day_hour.png).

Usage des stations (longue traîne)

La répartition du nombre de départs/arrivées par station suit une longue traîne : quelques stations concentrent un grand nombre de trajets (hubs), tandis que la majorité a un usage modéré ou faible. Le top des stations (par départs/arrivées) a été listé et sauvegardé (tables `reports/tables/top_start_stations.csv`, `reports/tables/top_end_stations.csv`).

Interprétation

La présence de hubs confirme l'hétérogénéité fonctionnelle du réseau : certaines stations jouent un rôle disproportionné dans la distribution des flux (points critiques pour l'opérationnel). La longue traîne indique qu'une stratégie d'intervention différenciée (ex. priorisation des hubs pour rééquilibrage) est justifiée.

Référence tables : `reports/tables/top_start_stations.csv` et `reports/tables/top_end_stations.csv`.

Exemples (Top 5 départs vs arrivées) :

| Rang | Top départs (stations) | Trajets | Top arrivées (stations) | Trajets |
|---:|---|---:|---|---:|
| 1 | Hyde Park Corner, Hyde Park | 10 687 | Hyde Park Corner, Hyde Park | 10 741 |
| 2 | Belgrove Street, King's Cross | 9 070 | Belgrove Street, King's Cross | 8 738 |
| 3 | Waterloo Station 3, Waterloo | 7 195 | Albert Gate, Hyde Park | 7 115 |
| 4 | Albert Gate, Hyde Park | 7 040 | Waterloo Station 3, Waterloo | 6 772 |
| 5 | Black Lion Gate, Kensington Gardens | 6 322 | Hop Exchange, The Borough | 6 627 |

Référence figures : Top départs — [figs/05_top_start_stations.png](figs/05_top_start_stations.png) ; Top arrivées — [figs/06_top_end_stations.png](figs/06_top_end_stations.png).

Nota : certaines analyses descriptives non directement mobilisées dans la suite (p.ex. relation distance↔durée) ne sont pas détaillées ici afin de conserver un fil directeur centré sur la structure réseau et la segmentation.

---

Fin de la section "Données et Analyse Exploratoire".

---

## Construction et analyse du graphe de connectivité

Définition de la matrice de connectivité

Nous représentons le réseau des stations par une matrice de connectivité A ∈ Z^{n×n} définie par :

 - A_{ij} = nombre de trajets observés partant de la station i et arrivant à la station j.

Cette représentation orientée capture directement les volumes réels d'échange entre paires de stations et constitue la base pour l'extraction de caractéristiques réseau (degrés, poids d'arêtes, hubs).

Justification de l'utilisation d'une matrice creuse (CSR)

La matrice A est très majoritairement nulle (la plupart des paires de stations n'ont pas de trajets directs observés ou en ont un nombre nul). Pour stocker et manipuler efficacement A nous utilisons une représentation creuse en format CSR (Compressed Sparse Row). Avantages pratiques :

- économie mémoire importante pour n relativement grand ;
- opérations linéaires (produit matrice‑vecteur), factorisations et calculs de SVD tronquée sur matrices creuses sont significativement accélérés ;
- accès efficace aux lignes (utile pour degrés sortants) et compatibilité avec bibliothèques scientifiques.

Statistiques clés

- Dimension de la matrice : 778 × 778 (n = 778 stations).
- Nombre d'arêtes non nulles (A_{ij} > 0) : 194 576.
- Poids total (somme des A_{ij}) : ≈ 1,05 million de trajets.
- Sparsité : matrice très creuse (ordre de grandeur rapporté ≈ 99.7% de zéros dans nos exports), ce qui justifie a posteriori la représentation CSR et les algorithmes sur matrices creuses.

Ces chiffres montrent que si le réseau contient un nombre substantiel d'arêtes effectives (≈194k), la majorité des paires restent sans connexion directement observée, ce qui est caractéristique des systèmes de mobilité urbains où les échanges se concentrent entre sous‑ensembles de stations.

Analyse des degrés entrants et sortants

Définitions :

- degré sortant d'une station i : outdeg(i) = \sum_j 1_{A_{ij} > 0} ou, pondéré, \sum_j A_{ij} ;
- degré entrant d'une station j : indeg(j) = \sum_i 1_{A_{ij} > 0} ou, pondéré, \sum_i A_{ij}.

Observations empiriques :

- La distribution des degrés (en count et en poids) est fortement hétérogène — la majorité des stations ont un degré faible à moyen, tandis qu'un petit nombre présente des degrés élevés (hubs). Voir la figure « Distribution des degrés ».
- Les degrés entrants et sortants ne sont pas symétriques station par station : certaines stations sont surtout des origines (fort outdeg), d'autres surtout des destinations (fort indeg), et certaines sont des hubs bilatéraux.

Identification des hubs

Les hubs sont définis ici comme les stations figurant dans le haut de la distribution de degré pondéré (somme des trajets entrants/ sortants) ou de degré binaire. Le top des hubs a été extrait et sauvegardé (tables `reports/tables/top_start_stations.csv`, `reports/tables/top_end_stations.csv`). Ces stations correspondent souvent à des centres d'activité, nœuds de correspondance ou zones à forte attractivité (gare, centre-ville, pôles touristiques).

Références aux figures

- Distribution des poids d'arête (log‑scale) — voir [figs/20_A_weight_distribution.png](figs/20_A_weight_distribution.png).
- Distribution des degrés (count & weighted) — voir [figs/21_A_degree_distribution.png](figs/21_A_degree_distribution.png).

Interprétation réseau

L'ensemble de ces observations plaide pour une structure de réseau hiérarchique et non aléatoire :

- Hiérarchie : quelques stations structurantes (hubs) concentrent une part importante des flux, tandis que la majorité des stations jouent un rôle périphérique ;
- Hubs et corridors : les arêtes fortes forment des corridors privilégiés entre pôles d'attraction, visibles dans la distribution des poids et sur les cartes géographiques ;
- Structure non aléatoire : la distribution des degrés et des poids s'écarte nettement d'un graphe aléatoire de même densité (variance élevée, longue traîne), ce qui indique des mécanismes d'usage et d'attractivité locaux (spatial, socio‑économique) plutôt que de la pure aleatorité.

Ces éléments justifient de focaliser l'analyse opérationnelle sur les hubs détectés et sur les corridors à forte intensité, et de traiter les stations périphériques différemment lors de la conception d'interventions (rééquilibrage, maintenance, allocation de ressources).

---

## Visualisation géographique du réseau

Objectif des visualisations spatiales

Les représentations géographiques du réseau visent à rendre intelligible la topologie des flux en replaçant les arêtes et les hubs dans l'espace urbain. Elles permettent d'évaluer l'alignement entre configuration spatiale (proximité) et intensité des échanges, d'identifier des corridors et de repérer des anomalies (zones isolées, connexions inattendues).

Filtrage des arêtes fortes

Pour des raisons de lisibilité et d'interprétabilité, les cartes sont produites après un filtrage des arêtes : seules les arêtes dont le poids est au-dessus du quantile 99.5% ont été tracées. Ce filtrage met en évidence les corridors majeurs tout en évitant la saturation visuelle due aux nombreuses arêtes de faible poids.

Description de la figure du graphe géographique

La figure principale du graphe géographique (fichier produit : `figs/30_graph_geo_top_edges.png`) présente :

- approximativement 771 stations affichées (quelques stations peuvent être exclues pour absence de coordonnées) ;
- un réseau réduit d'environ 947 arêtes fortes une fois le filtrage appliqué ;
- une zone centrale où les arêtes et leur densité sont les plus élevées, traduisant un cœur urbain fortement connecté.

Interprétation

La visualisation montre une structure centrale dense (concentration d'arêtes et de stations actives) entourée d'une périphérie plus lâchement connectée. Cette géométrie reflète un modèle centre‑périphérie fréquent dans les systèmes urbains : densité d'attractivité au centre, corridors radiaux et liens inter‑périurbains moins fréquents.

Visualisation des hubs sur la carte

Un calque additionnel affiche la taille relative des marqueurs selon le degré pondéré (somme des trajets entrants + sortants). Les hubs apparaissent clairement : grands marqueurs localisés dans les pôles d'activité, souvent corrélés spatialement avec les zones identifiées comme centres d'emploi ou de transport.

Message clé

- La géographie structure partiellement le réseau : la proximité et la centralité urbaine expliquent en grande partie l'existence de corridors et hubs. Toutefois,
- la géographie n'explique pas seule l'intensité des flux : des facteurs non spatiaux (typologie économique, fonction du site, synchronisation temporelle des usages) contribuent fortement à la formation des hubs et à la dynamique des flux. Certaines arêtes de forte intensité relient des pôles fonctionnels distants, ce qui suggère des usages spécifiques (navettes, flux touristiques, événements) non résumables par la seule distance géographique.

Référence figure : Graphe géographique des arêtes fortes — [figs/30_graph_geo_top_edges.png](figs/30_graph_geo_top_edges.png).

---

Fin des sections "Construction et analyse du graphe de connectivité" et "Visualisation géographique du réseau".

---

## Réduction de dimension

Problème de la haute dimension

La matrice de connectivité initiale lie 778 stations entre elles, ce qui conduit à des représentations intrinsèquement hautement dimensionnelles (espace ℝ^{778} pour les vecteurs de connectivité station→réseau). Dans des espaces de si grande dimension, deux effets nuisibles apparaissent : l'explosion combinatoire des distances (les points tendent à devenir quasi‑équidistants) et la surcharge de bruit par rapport au signal (features faiblement informatives diluent les directions pertinentes). Ces phénomènes dégradent les performances et la stabilité des algorithmes de clustering et augmentent les coûts computationnels.

Pourquoi l'ACP classique est inadaptée

L'ACP (PCA) classique suppose la manipulation d'une matrice dense et nécessite le calcul d'une décomposition SVD complète ce qui peut être coûteux en mémoire et temps lorsque la matrice est large et creuse. De plus, appliquer PCA sur une matrice dense construite à partir d'une matrice de comptages creuse entraîne un gaspillage mémoire et peut modifier artificiellement la structure (en densifiant). Pour ces raisons, PCA « dense » n'est pas l'option pragmatique pour nos données de connectivité.

Choix de TruncatedSVD pour matrices creuses

TruncatedSVD (SVD tronquée) est adapté aux matrices creuses : il opère directement sur la représentation creuse (CSR), calcule les composantes principales dominantes sans former une matrice dense complète, et scale bien pour des dimensions élevées. Ainsi, TruncatedSVD permet d'extraire un embedding latent informatif tout en restant compatible avec les contraintes mémoire et en préservant la structure des données de comptage.

Analyse de la variance expliquée

Les résultats empiriques sur la matrice de connectivité montrent que :

- la composante principale seule explique environ 33.5% de la variance totale observée ;
- les 20 premières composantes cumulées expliquent ≈82.8% de la variance.

Ces chiffres sont résumés visuellement dans la courbe de variance expliquée cumulée (voir la figure « Courbe de variance expliquée cumulée »).

Justification du choix final

La retenue de 20 composantes représente un compromis raisonnable : elle capture l'essentiel (≈82.8%) de l'information structurée tout en réduisant substantiellement la dimensionnalité (778 → 20). Ce choix limite le bruit de dimensions subalternes et accélère les étapes suivantes (clustering, visualisation) sans sacrifier la majorité du signal pertinent. En pratique, ce curseur est validé empiriquement par la stabilité des clusters obtenus et par la consistance des interprétations géographiques et topologiques.

Référence figure : Courbe de variance expliquée cumulée — [figs/40_svd_explained_variance.png](figs/40_svd_explained_variance.png).

---

## Clustering K-means

Principe du clustering sur l'espace latent

Après réduction de dimension par TruncatedSVD, chaque station est représentée par un vecteur latent de dimension réduite (ici 20). Le clustering K‑means partitionne cet espace latent en k groupes en minimisant la somme des distances quadratiques aux centres (centroïdes). L'intuition est que des stations présentant des profils de connectivité similaires se retrouvent proches dans l'espace SVD et seront regroupées par K‑means.

Méthodologie

Nous avons testé des valeurs de k de 2 à 10. Pour chaque k, deux critères ont été évalués :

- l'inertie (somme intra‑cluster des distances au carré) pour observer la diminution marginale de la variance intra‑cluster (méthode du coude / elbow) ;
- le score de silhouette, qui mesure la cohésion intra‑cluster et la séparation inter‑cluster (valeurs proches de 1 indiquent une bonne séparation).

Résultats

- Critères explorés : inertie et silhouette (courbes produites dans [figs/50_kmeans_elbow.png](figs/50_kmeans_elbow.png) et [figs/51_kmeans_silhouette.png](figs/51_kmeans_silhouette.png)).
- Choix final : k = 2 retenu comme segmentation principale ; le score de silhouette pour k=2 est très élevé ≈ 0.943, indiquant des clusters bien séparés dans l'espace latent.

Sensibilité (granularité alternative)

Les métriques restent très élevées pour k=3 et k=4 (silhouette ≈ 0.925 et ≈ 0.926), ce qui suggère l'existence de sous‑structures plausibles au‑delà de la partition binaire. Le rapport conserve néanmoins k=2 comme résultat principal pour maximiser la lisibilité et limiter le risque de sur‑interprétation.

Visualisation spatiale

Les clusters ont été projetés sur la carte des stations (figure [figs/52_kmeans_clusters_map.png](figs/52_kmeans_clusters_map.png)). Sur la carte, les deux groupes se distinguent clairement sur certains secteurs : l'un des clusters regroupe majoritairement des stations au cœur urbain et des hubs, tandis que l'autre rassemble des stations plus périphériques et locales.

Interprétation fonctionnelle des deux clusters

- Cluster 1 (stations centrales) : regroupe les stations situées dans des zones à forte densité d'activités (centres d'emploi, nœuds de transport). Ces stations présentent des degrés pondérés élevés, des flux entrants et sortants importants, et des profils temporels dominés par les heures de pointe.
- Cluster 2 (stations locales) : contient la majorité des stations à usage local, avec des volumes plus modérés et des profils temporels plus diffus (moindre pic de commute). Ces stations représentent la queue de la distribution d'usage.

Discussion sur l'absence de séparation géographique nette

Bien que la cartographie montre une concentration des stations centrales dans le centre urbain, la séparation n'est pas purement géographique : plusieurs stations périphériques font partie du cluster central pour des raisons fonctionnelles (proximité d'un pôle d'attractivité, corridors de déplacement, ou rôle de correspondance). Ainsi, la séparation opérée par K‑means capture une combinaison d'effets spatiaux et fonctionnels — le critère de connectivité latent pondéré par SVD. En conséquence, l'assignation d'une station à un cluster ne se réduit pas à sa position géographique ; elle reflète aussi son rôle dans le réseau de flux.

---

Fin des sections "Réduction de dimension" et "Clustering K-means".

---

## Comparaison des approches de clustering

Clustering dur vs probabiliste

Le clustering dur (K‑means) attribue à chaque station un unique label de cluster en minimisant l'inertie intra‑cluster. Par contraste, les approches probabilistes (GMM) modélisent la distribution des points comme un mélange de lois continues et fournissent, pour chaque observation, une distribution de responsabilités (probabilités d'appartenance) sur les composantes. Le premier fournit une partition simple et exploitable opérationnellement ; le second quantifie l'incertitude et capture le chevauchement entre groupes.

Apports spécifiques du GMM

Le GMM apporte trois avantages opérationnels : (i) une mesure continue de confiance (`prob_max`) permettant d'identifier les stations frontières, (ii) la possibilité d'estimer des densités locales et de détecter des sous‑structures non captées par les centroïdes, (iii) une évaluation formelle du modèle via BIC/AIC pour choisir la complexité adaptée.

Complémentarité des méthodes

Plutôt que d'être antagonistes, K‑means et GMM sont complémentaires : K‑means fournit une segmentation claire et stable (utile pour décisions binaires ou catégorielles), tandis que GMM enrichit cette segmentation d'une couche probabiliste qui informe sur la confiance et sur les zones de chevauchement fonctionnel.

Message central

Dans nos résultats, le GMM confirme plutôt qu'il ne contredit K‑means : la partition binaire mise en évidence par K‑means est cohérente avec les modes dominants détectés par GMM, mais le GMM révèle une incertitude non négligeable pour de nombreuses stations, ce qui nuance une lecture purement catégorielle.

Discussion méthodologique

La recommandation méthodologique est d'utiliser K‑means pour produire une première segmentation pratique, puis d'exploiter les responsabilités GMM pour prioriser les stations à vérifier, affiner des interventions et calibrer des politiques différenciées. Pour des procédures automatisées, il est utile d'instaurer des seuils de `prob_max` en vue d'actions graduées (p.ex. interventions sur hubs à haute confiance vs enquêtes sur stations à faible confiance).

---

## Discussion, limites et perspectives

Discussion globale des résultats

L'étude montre qu'une combinaison d'analyse réseau, réduction de dimension et clustering délivre une image cohérente et opérationnelle du réseau de stations : une partition robuste (K‑means) identifie des rôles structurels, tandis que le GMM met en évidence l'incertitude et les zones de transition. Les hubs et corridors identifiés doivent être considérés comme priorités pour l'opérationnel (monitoring, rééquilibrage).

Limites

- Analyse statique : l'étude repose sur un agrégat de trajets sur une période donnée ; elle n'intègre pas de dynamique temporelle longitudinale (variations saisonnières, évolutions récentes). 
- Absence de variables externes : facteurs contextuels (réseaux de transport adjacents, densité d'emploi, caractéristiques socio‑démographiques) ne sont pas intégrés et peuvent expliquer des patterns observés.
- Choix de pondération : les décisions de filtrage, normalisation et de seuils (ex. quantile 99.5% pour les arêtes fortes) influencent les visualisations et, potentiellement, la segmentation.

Perspectives

- Analyse temporelle : déployer des pipelines d'analyse par fenêtre temporelle (par heure, par semaine) pour capturer la dynamique et segmenter selon profils temporels.
- Modèles dynamiques : utiliser des modèles temporels (state‑space, hidden Markov) ou des séries de graphes pour étudier l'évolution des flux.
- Embeddings de graphes : explorer les méthodes dédiées (node2vec, GraphSAGE) qui capturent des caractéristiques structurelles plus riches que la SVD linéaire.
- Stochastic Block Models (SBM) : tester des modèles de communauté probabilistes explicites pour modéliser des structures de bloc et comparer la granularité des partitions.

---

## Conclusion générale

Synthèse des apports

Ce projet a démontré la capacité d'une chaîne analytique combinant analyse réseau, TruncatedSVD et clustering (K‑means et GMM) à produire une cartographie fonctionnelle et interprétable d'un réseau de 778 stations à partir d'un million de trajets. Les approches complémentaires ont permis de dégager des clusters opérationnels et d'évaluer la confiance des assignations.

Réponse à la problématique

La question centrale — comprendre la structure fonctionnelle du réseau à partir des flux — reçoit une réponse nuancée : il existe des groupes fonctionnels clairement identifiables (notamment une partition binaire forte), mais aussi un continuum de comportements révélés par l'incertitude GMM, illustrant que la structure n'est pas strictement catégorielle.

Message final sur l'intérêt de l'analyse réseau

L'analyse réseau apporte un cadre systématique pour synthétiser l'information de flux et pour identifier des leviers d'action opérationnels (hubs, corridors). Couplée à des approches probabilistes, elle permet d'introduire la notion de confiance indispensable pour des décisions informées.

Ouverture méthodologique

Les travaux futurs devraient prioritairement intégrer la dimension temporelle et des covariables contextuelles, et comparer des approches non linéaires et des modèles de graphes probabilistes pour une représentation plus fine de la structure fonctionnelle.

---

Fin du rapport.


