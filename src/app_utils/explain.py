"""Explications pédagogiques centralisées et contenu éducatif pour l'application."""

from typing import Dict

# ============================================================================
# Explications EDA
# ============================================================================

EDA_EXPLANATIONS = {
    "duration": {
        "what": """
La distribution des durées montre une **longue traîne** typique : 
- La majorité des trajets durent entre 5 et 20 minutes (médiane ~12 min)
- Une minorité de trajets dépassent 1 heure
- L'échelle logarithmique révèle la structure complète
        """,
        "why": """
Cette distribution s'explique par les **types d'usages** :
- **Trajets courts** : navettes domicile-travail, correspondances, trajets utilitaires
- **Trajets moyens** : déplacements quotidiens en ville
- **Trajets longs** : loisirs, tourisme, transferts inter-modaux
        """,
        "implication": """
**Implications pour la modélisation** :
- Nécessité d'utiliser des échelles logarithmiques pour la visualisation
- Les outliers (trajets très longs) peuvent biaiser certaines métriques
- Le système est optimisé pour des trajets courts et moyens
        """,
    },
    "temporal": {
        "what": """
Les patterns temporels révèlent deux **pics quotidiens** nets :
- **Pic du matin** : 8h-9h (heure de pointe)
- **Pic du soir** : 17h-18h (retour du travail)
- **Jours ouvrables** > week-end (lundi-vendredi plus chargés)
        """,
        "why": """
Ce pattern est typique des **systèmes de mobilité urbaine pendulaire** :
- Déplacements domicile ↔ travail aux heures de pointe
- Usage plus récréatif le week-end (plus faible volume)
- Profil d'usage **utilitaire** dominant
        """,
        "implication": """
**Conséquences opérationnelles** :
- Dimensionnement du parc de vélos selon les pics
- Nécessité de redistribution inter-stations
- Les hubs centraux subissent une forte pression aux heures de pointe
        """,
    },
    "stations": {
        "what": """
L'analyse des stations révèle une **forte hétérogénéité** :
- Top 20 stations concentrent une part significative du trafic
- Stations centrales (Hyde Park Corner, Waterloo) dominent largement
- Distribution très déséquilibrée (loi de puissance)
        """,
        "why": """
Cette **inégalité spatiale** reflète :
- La densité d'emplois et d'activités dans le centre de Londres
- Les gares et hubs de transport (Waterloo, King's Cross)
- L'attractivité touristique (Hyde Park, Westminster)
        """,
        "implication": """
**Implications stratégiques** :
- Nécessité de stations "hub" avec grande capacité
- Gestion complexe du rééquilibrage spatial
- Risque de saturation aux heures de pointe sur les hubs
        """,
    },
}

# ============================================================================
# Explications Connectivité
# ============================================================================

CONNECTIVITY_EXPLANATIONS = {
    "matrix": {
        "what": """
La matrice de connectivité A (778×778) est **très creuse** :
- ~99.5% de zéros (sparsité élevée)
- Seulement ~0.5% des paires de stations sont directement connectées
- Poids des arêtes = nombre de trajets entre deux stations
        """,
        "why": """
Cette **sparsité** est naturelle :
- Les usagers privilégient les **trajets courts** (proximité géographique)
- Peu de trajets inter-quartiers longs
- Stations distantes géographiquement sont rarement connectées
        """,
        "implication": """
**Conséquences méthodologiques** :
- Utilisation obligatoire de matrices creuses (CSR) pour l'efficacité mémoire
- TruncatedSVD adapté aux matrices creuses (vs PCA classique dense)
- Le graphe est localement dense, globalement sparse
        """,
    },
    "degrees": {
        "what": """
La distribution des degrés montre une **structure hub-and-spoke** :
- Majorité des stations : degré faible à moyen (50-150 connexions)
- Hubs majeurs : degré élevé (>300 connexions directes)
- Distribution log-normale typique des réseaux réels
        """,
        "why": """
Cette hiérarchie reflète :
- **Hubs centraux** : gares, parcs, centres d'affaires
- **Stations locales** : desservent des quartiers résidentiels
- Principe de **préférence d'attachement** (stations populaires attirent plus de trafic)
        """,
        "implication": """
**Structure fonctionnelle** :
- Le réseau est robuste à la défaillance de stations locales
- Vulnérable à la saturation des hubs
- Les clusters reflètent cette hiérarchie
        """,
    },
    "graph_geo": {
        "what": """
La visualisation géographique (top 0.5% des arêtes) montre :
- **Corridors principaux** : artères majeures de Londres
- **Clusters géographiques** : quartiers denses (Westminster, City, Soho)
- Arêtes fortes = trajets fréquents entre stations proches
        """,
        "why": """
Cette structure spatiale s'explique par :
- La **proximité géographique** (trajets courts dominants)
- Les axes de transport (ponts, rues principales)
- La densité urbaine et l'activité économique
        """,
        "implication": """
**Insight spatial** :
- Le réseau reflète la morphologie urbaine
- Les clusters géographiques ne correspondent pas toujours aux clusters fonctionnels
- Importance de la connectivité inter-quartiers
        """,
    },
}

# ============================================================================
# Explications SVD
# ============================================================================

SVD_EXPLANATIONS = {
    "variance": {
        "what": """
La **décomposition SVD** révèle :
- 20 composantes → ~82.8% de variance expliquée
- Décroissance rapide initiale, puis plateau
- Les premières composantes capturent les patterns majeurs
        """,
        "why": """
Cette structure indique :
- Le réseau a une **structure latente de basse dimension**
- Quelques modes dominants (hubs, corridors principaux)
- Beaucoup de "bruit" haute dimension (variations locales)
        """,
        "implication": """
**Justification du choix n=20** :
- Compromis variance expliquée vs complexité
- Suffisant pour capturer la structure fonctionnelle
- Évite le sur-apprentissage (bruit haute dimension)
        """,
    },
    "method": {
        "what": """
**TruncatedSVD** vs PCA classique :
- TruncatedSVD fonctionne directement sur matrice creuse (CSR)
- PCA classique nécessiterait densification (778×778 = énorme!)
- Résultats équivalents pour matrices centrées
        """,
        "why": """
**Contrainte de scalabilité** :
- Matrice A est creuse (99.5% de zéros)
- Densification = 778² × 8 bytes = ~4.8 MB (acceptable) MAIS...
- TruncatedSVD exploite la structure creuse = beaucoup plus rapide
        """,
        "implication": """
**Bonne pratique pour graphes creux** :
- Toujours préférer TruncatedSVD pour matrices creuses
- Sklearn l'optimise avec ARPACK (itératif)
- Passage à l'échelle sur réseaux plus grands
        """,
    },
}

# ============================================================================
# Explications K-means
# ============================================================================

KMEANS_EXPLANATIONS = {
    "choice": {
        "what": """
**K=2 émerge comme optimal** :
- Elbow : coude net à k=2
- Silhouette : maximum (~0.94) à k=2
- Au-delà : gain marginal faible
        """,
        "why": """
Cette **dichotomie** reflète :
- **Cluster 1** : hubs centraux, forte connectivité, stations de transit
- **Cluster 2** : stations locales/périphériques, usage résidentiel
- Séparation **fonctionnelle** > séparation géographique
        """,
        "implication": """
**Interprétation fonctionnelle** :
- Le réseau a une structure **centre/périphérie** claire
- Les hubs jouent un rôle structurant
- Cette dichotomie guide la gestion opérationnelle (capacité, redistribution)
        """,
    },
    "quality": {
        "what": """
**Silhouette ~0.94** = excellente qualité :
- Proche de 1.0 (séparation parfaite)
- Clusters très homogènes
- Peu de stations "ambiguës"
        """,
        "why": """
Cette qualité s'explique par :
- Les **hubs** vs **locales** sont structurellement différents
- Différences de degré, centralité, poids moyen des arêtes
- Pas de zone de transition floue
        """,
        "implication": """
**Robustesse** :
- Classification stable et reproductible
- Peu sensible aux variations d'initialisation
- Les clusters sont bien définis dans l'espace SVD
        """,
    },
    "map": {
        "what": """
La **carte des clusters** révèle :
- Cluster "hubs" (rouge/bleu selon convention) : centre de Londres
- Cluster "locales" : périphérie, mais pas uniquement
- Présence de hubs dans plusieurs quartiers
        """,
        "why": """
**Pas une simple dichotomie centre/périphérie** :
- Certains quartiers (Canary Wharf, King's Cross) ont leurs propres hubs
- Structure **multi-centrique** de Londres
- La fonctionnalité prime sur la géographie pure
        """,
        "implication": """
**Polycentrisme urbain** :
- Londres a plusieurs pôles d'activité
- Chaque pôle a son hub local
- Le réseau vélo reflète cette structure urbaine complexe
        """,
    },
}

# ============================================================================
# Explications GMM
# ============================================================================

GMM_EXPLANATIONS = {
    "criteria": {
        "what": """
**BIC et AIC** minimaux à k=2 :
- Confirme le résultat K-means
- Pas d'évidence pour k>2
- Modèle parcimonieux privilégié
        """,
        "why": """
Ces critères pénalisent la complexité :
- BIC plus conservateur (pénalité plus forte)
- AIC et BIC convergent → signal robuste
- Structure **unimodale dominante** dans chaque cluster
        """,
        "implication": """
**Cohérence méthodologique** :
- K-means, GMM et critères statistiques convergent
- La dichotomie n'est pas un artefact de méthode
- Validation croisée multiple = confiance élevée
        """,
    },
    "uncertainty": {
        "what": """
La **carte d'incertitude** (1 - prob_max) montre :
- Majorité des stations : incertitude très faible (<0.05)
- Presque toutes les stations sont quasi-uniforme en couleur
- Très peu de stations "frontières"
        """,
        "why": """
Cette **faible incertitude** s'explique par :
- Les deux clusters sont **bien séparés** dans l'espace SVD
- Peu de stations avec profil ambigu
- Structure discrète > structure continue
        """,
        "implication": """
**Limite du GMM ici** :
- Le modèle probabiliste n'apporte pas beaucoup vs K-means
- L'incertitude spatiale est faible (peu de zones de transition)
- K-means suffit pour cette structure claire
- GMM utile si on cherchait des sous-groupes fins (absent ici)
        """,
    },
}

# ============================================================================
# Conclusion et Points Clés
# ============================================================================

CONCLUSION_TAKEAWAYS = [
    {
        "title": "🚴 Profil d'usage pendulaire dominant",
        "content": "Le système Santander Cycles est principalement utilisé pour les trajets domicile-travail (pics matin/soir), avec une durée médiane de ~12 minutes. Usage utilitaire > loisir.",
    },
    {
        "title": "🎯 Structure centre/périphérie marquée",
        "content": "Le réseau présente une dichotomie fonctionnelle claire : hubs centraux vs stations locales. Les hubs (gares, parcs, centres d'affaires) concentrent le trafic.",
    },
    {
        "title": "🕸️ Graphe localement dense, globalement sparse",
        "content": "99.5% de sparsité : les usagers privilégient les trajets courts entre stations proches. Structure hub-and-spoke avec quelques hubs très connectés.",
    },
    {
        "title": "📉 Réduction de dimension efficace (SVD)",
        "content": "20 composantes capturent ~83% de variance. La structure du réseau est de basse dimension, dominée par quelques modes principaux (hubs, corridors).",
    },
    {
        "title": "🎯 K=2 optimal et robuste",
        "content": "Clustering très net (silhouette ~0.94) : hubs vs locales. Confirmé par K-means, GMM, BIC et AIC. Classification stable et reproductible.",
    },
    {
        "title": "🗺️ Polycentrisme urbain reflété",
        "content": "La carte des clusters révèle plusieurs pôles d'activité (City, Westminster, Canary Wharf). Le réseau vélo reflète la morphologie urbaine multi-centrique de Londres.",
    },
    {
        "title": "⚠️ Faible incertitude GMM",
        "content": "Presque toutes les stations ont une probabilité d'appartenance >0.95 à leur cluster. Structure discrète, pas de continuum. K-means suffit ici.",
    },
    {
        "title": "🔧 Implications opérationnelles",
        "content": "Nécessité de gérer le rééquilibrage spatial (hub→périphérie), dimensionner la capacité des hubs, et gérer les pics horaires (8h-9h, 17h-18h).",
    },
]

CONCLUSION_LIMITATIONS = """
### ⚠️ Limites de l'analyse

1. **Période limitée** : Données sur 5 semaines (août-septembre 2017). Pas de saisonnalité annuelle.
2. **Pas de données météo** : La météo influence fortement l'usage du vélo (pluie, température).
3. **Pas de données socio-économiques** : Impossible de profiler les usagers (résidents, touristes, etc.).
4. **Matrice agrégée** : Perte de la dimension temporelle dans A (tous les trajets empilés).
5. **Clustering binaire** : K=2 est optimal mais peut masquer des sous-groupes fins (stations touristiques vs résidentielles).
6. **Pas de prédiction** : Analyse descriptive, pas de modèle prédictif de la demande.
"""

CONCLUSION_PERSPECTIVES = """
### 🔮 Perspectives

1. **Analyse temporelle** : Construire une série de matrices A_t (par heure, jour) pour capturer la dynamique.
2. **Prédiction de flux** : Modèle de prévision de la demande (LSTM, GNN) pour optimiser la redistribution.
3. **Clustering temporel** : Identifier des profils d'usage station (matin, soir, week-end).
4. **Intégration multi-modale** : Coupler avec transports en commun (Tube, bus) pour comprendre les correspondances.
5. **Analyse causale** : Impact de la météo, événements, travaux sur l'usage.
6. **Optimisation** : Algorithmes de redistribution optimale (Integer Programming, Reinforcement Learning).
"""


def get_eda_explanation(key: str) -> Dict[str, str]:
    """Obtenir l'explication EDA par clé."""
    return EDA_EXPLANATIONS.get(key, {})


def get_connectivity_explanation(key: str) -> Dict[str, str]:
    """Obtenir l'explication connectivité par clé."""
    return CONNECTIVITY_EXPLANATIONS.get(key, {})


def get_svd_explanation(key: str) -> Dict[str, str]:
    """Obtenir l'explication SVD par clé."""
    return SVD_EXPLANATIONS.get(key, {})


def get_kmeans_explanation(key: str) -> Dict[str, str]:
    """Obtenir l'explication K-means par clé."""
    return KMEANS_EXPLANATIONS.get(key, {})


def get_gmm_explanation(key: str) -> Dict[str, str]:
    """Obtenir l'explication GMM par clé."""
    return GMM_EXPLANATIONS.get(key, {})
