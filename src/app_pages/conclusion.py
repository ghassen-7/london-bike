"""Page de conclusion - Enseignements clés, limitations et perspectives."""

import streamlit as st
from datetime import datetime
from pathlib import Path
from src.app_utils import explain


def show():
    """Afficher la page de conclusion."""
    
    st.title("🎓 Conclusions & Aperçus")
    
    st.markdown(
        """
        Après avoir traversé le pipeline d'analyse complet—des données brutes de trajets au clustering—
        nous synthétisons les **conclusions clés**, discutons des **limitations**, et proposons des **directions futures**.
        """
    )
    
    # Key takeaways
    st.markdown("---")
    st.header("🎯 Points Clés")
    
    st.markdown(
        """
        Voici les **aperçus les plus importants** de notre analyse du réseau de vélos en libre-service de Londres:
        """
    )
    
    takeaways = explain.CONCLUSION_TAKEAWAYS
    
    for i, takeaway in enumerate(takeaways, 1):
        with st.expander(f"{takeaway['title']}"):
            st.markdown(takeaway["content"])
    
    # Executive summary
    st.markdown("---")
    st.header("📋 Résumé Exécutif")
    
    st.markdown(
        """
        <div class="success-box">
        <strong>🚴 Santander Cycles de Londres: Un Portrait Orienté Données</strong><br><br>
        
        Le réseau Santander Cycles à Londres (778 stations, ~1M de trajets sur 5 semaines en août-sept. 2017) 
        présente une <strong>dichotomie fonctionnelle claire</strong>: <strong>hubs</strong> (stations centrales 
        avec haute connectivité, près des nœuds de transport et zones commerciales) vs <strong>stations locales</strong> 
        (zones résidentielles, connectivité plus faible).<br><br>
        
        <strong>📊 Caractéristiques Structurelles</strong><br>
        • <strong>Réseau parcimonieux</strong> (99,5% de parcimonie): les utilisateurs préfèrent les trajets courts (médiane ~12 min) 
        entre stations proches<br>
        • <strong>Topologie en moyeu et rayon</strong>: peu de hubs avec degré très élevé, nombreuses locales avec degré modéré<br>
        • <strong>Structure de rang faible</strong>: 20 composantes SVD capturent ~83% de la variance<br>
        • <strong>Forme urbaine polycentrique</strong>: plusieurs hubs à travers Londres reflètent la structure multi-centrée de la ville<br><br>
        
        <strong>🎯 Aperçus du Clustering</strong><br>
        • <strong>K=2 optimal</strong>: confirmé par le coude, silhouette (~0.94), BIC et AIC<br>
        • <strong>Structure discrète</strong>: Incertitude GMM très faible (~5%), pas de frontières floues<br>
        • <strong>Fonctionnel > géographique</strong>: clusters définis par les modèles de connectivité, pas la localisation<br><br>
        
        <strong>⏰ Modèles d'Utilisation</strong><br>
        • <strong>Dominé par les navetteurs</strong>: pics matin (8-9h) et soir (17-18h)<br>
        • <strong>Jours de semaine > week-end</strong>: usage utilitaire prédomine<br>
        • <strong>Popularité des stations selon loi de puissance</strong>: top 20 stations gèrent une part disproportionnée du trafic<br><br>
        
        <strong>🔧 Implications Opérationnelles</strong><br>
        • Les hubs nécessitent une <strong>capacité élevée</strong> et un <strong>rééquilibrage fréquent</strong><br>
        • Gestion des heures de pointe critique (8-9h, 17-18h)<br>
        • Redistribution spatiale essentielle (flux hubs → périphérie)<br>
        • Stratégie de gestion à deux niveaux: intensive pour hubs, légère pour locales
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    # Limitations
    st.markdown("---")
    st.header("⚠️ Limitations")
    
    st.markdown(explain.CONCLUSION_LIMITATIONS)
    
    # Future perspectives
    st.markdown("---")
    st.header("🔮 Perspectives Futures")
    
    st.markdown(explain.CONCLUSION_PERSPECTIVES)
    
    # Methodological summary
    st.markdown("---")
    st.header("🔬 Résumé Méthodologique")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(
            """
            <div class="insight-box">
            <strong>📚 Techniques Utilisées</strong><br>
            • Analyse Exploratoire des Données (EDA)<br>
            • Construction de graphe (matrice CSR parcimonieuse)<br>
            • Décomposition en Valeurs Singulières (TruncatedSVD)<br>
            • Clustering K-means<br>
            • Modèles de Mélange Gaussiens (GMM)<br>
            • Sélection de modèle (Coude, Silhouette, BIC, AIC)<br>
            • Visualisation géographique (NetworkX, Matplotlib)
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    with col2:
        st.markdown(
            """
            <div class="insight-box">
            <strong>💻 Pile Technologique</strong><br>
            • Python 3.x<br>
            • NumPy, Pandas, SciPy<br>
            • Scikit-learn (SVD, K-means, GMM)<br>
            • Matplotlib, Seaborn<br>
            • NetworkX (viz de graphe)<br>
            • Streamlit (tableau de bord)
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    # Export functionality
    st.markdown("---")
    st.header("💾 Exporter le Résumé")
    
    st.markdown(
        """
        Vous pouvez exporter un résumé textuel de cette analyse pour référence hors ligne ou rapport.
        """
    )
    
    if st.button("📄 Générer le Résumé Texte"):
        summary_text = generate_summary_text()
        
        # Create download button
        st.download_button(
            label="⬇️ Télécharger le Résumé (TXT)",
            data=summary_text,
            file_name=f"london_bikeshare_summary_{datetime.now().strftime('%Y%m%d')}.txt",
            mime="text/plain",
        )
        
        st.success("✅ Résumé généré! Cliquez sur le bouton ci-dessus pour télécharger.")
    
    # Final message
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
        border-radius: 10px; color: white;">
        <h3 style="color: white;">🎉 Merci d'avoir exploré cette analyse!</h3>
        <p>Ce tableau de bord démontre la puissance de combiner la <strong>théorie des graphes</strong>, 
        la <strong>réduction de dimensionnalité</strong>, et l'<strong>apprentissage automatique</strong> 
        pour comprendre des systèmes complexes de mobilité urbaine.</p>
        <p><strong>Questions? Commentaires?</strong> N'hésitez pas à explorer le code et la méthodologie!</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    # Credits
    st.markdown("---")
    st.markdown(
        """
        <small>
        <strong>📚 Jeu de Données</strong>: Transport for London (TfL) Santander Cycles<br>
        <strong>📅 Période</strong>: 15 août - 19 septembre 2017<br>
        <strong>🛠️ Outils</strong>: Python, Streamlit, Scikit-learn, NetworkX<br>
        <strong>📊 Analyse</strong>: Pipeline complet de l'EDA au clustering<br>
        <strong>🎓 Contexte</strong>: Projet de Science des Données 2024-2025
        </small>
        """,
        unsafe_allow_html=True,
    )


def generate_summary_text() -> str:
    """Générer un résumé textuel pour export."""
    
    summary = f"""
ANALYSE DU RÉSEAU DE VÉLOS EN LIBRE-SERVICE DE LONDRES - RAPPORT RÉCAPITULATIF
{'='*80}

Généré: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

{'='*80}
1. VUE D'ENSEMBLE DU PROJET
{'='*80}

Jeu de Données: Santander Cycles (Londres)
Période: 15 août - 19 septembre 2017 (35 jours)
Stations: 778
Trajets Totaux: ~1,046,982
Durée Médiane: ~12 minutes

Pipeline d'Analyse:
1. Analyse Exploratoire des Données (EDA)
2. Construction du Réseau (matrice de connectivité A)
3. Analyse de Graphe (parcimonie, distribution des degrés, hubs)
4. Réduction de Dimensionnalité (SVD à 20 composantes)
5. Clustering K-means (k=2, silhouette ~0.94)
6. Modèle de Mélange Gaussien (clustering probabiliste)
7. Aperçus & Recommandations

{'='*80}
2. RÉSULTATS CLÉS
{'='*80}

✓ DICHOTOMIE FONCTIONNELLE (K=2)
  - Le réseau présente une structure binaire claire: hubs vs locales
  - Score silhouette ~0.94 indique une excellente séparation
  - Confirmé par plusieurs méthodes (K-means, GMM, BIC, AIC)

✓ PARCIMONIE EXTRÊME (99,5%)
  - Seulement ~0,5% des paires de stations possibles sont connectées
  - Les utilisateurs préfèrent fortement les trajets courts entre stations proches
  - Topologie en moyeu et rayon domine

✓ STRUCTURE DE RANG FAIBLE
  - Seulement 20 composantes SVD capturent ~83% de la variance
  - Le réseau a une forte structure sous-jacente de faible dimension
  - Peu de modes majeurs (hubs, corridors) dominent

✓ MODÈLE DE NAVETTEUR
  - Pics clairs matin (8-9h) et soir (17-18h)
  - Usage jours de semaine >> week-end (utilitaire > récréatif)
  - Popularité des stations selon loi de puissance (top 20 gèrent la plupart du trafic)

✓ FORME URBAINE POLYCENTRIQUE
  - Plusieurs clusters de hubs (Westminster, City, Canary Wharf, King's Cross)
  - Reflète la structure multi-centrée de Londres
  - Clustering fonctionnel > clustering purement géographique

✓ INCERTITUDE TRÈS FAIBLE (GMM)
  - Confiance moyenne d'assignation ~95%
  - Peu de stations limites (frontières discrètes)
  - GMM confirme plutôt qu'il n'étend les résultats de K-means

{'='*80}
3. IMPLICATIONS OPÉRATIONNELLES
{'='*80}

• Hubs (Cluster 0): Nécessitent capacité élevée, rééquilibrage fréquent, gestion heures de pointe
• Locales (Cluster 1): Usage stable, gestion plus légère
• Horaires critiques: 8-9h (pic matin), 17-18h (pic soir)
• Flux spatial: Flux sortant net des hubs vers périphérie le jour, inverse la nuit
• Planification capacité: Différencier par cluster (hubs haute capacité, locales standard)

{'='*80}
4. LIMITATIONS
{'='*80}

• Fenêtre temporelle limitée (5 semaines, pas de variation saisonnière)
• Pas de données météo (la météo affecte fortement l'usage des vélos)
• Pas de démographie des utilisateurs (impossible de profiler les types de cyclistes)
• Matrice agrégée (dynamiques temporelles effondrées)
• Clustering binaire (peut masquer des sous-groupes plus fins)
• Descriptif seulement (pas de modélisation prédictive)

{'='*80}
5. DIRECTIONS FUTURES
{'='*80}

• Analyse temporelle: Construire des matrices A(t) variant dans le temps pour capturer les dynamiques
• Modélisation prédictive: Prévoir la demande (LSTM, GNN) pour optimisation
• Profilage utilisateur: Clusteriser les trajets (pas les stations) pour identifier les types d'usage
• Intégration multi-modale: Lier avec données Tube/bus pour analyse intermodale
• Inférence causale: Impact météo, effets événementiels, changements d'infrastructure
• Optimisation: Algorithmes de rééquilibrage (Programmation Entière, RL)

{'='*80}
6. RÉSUMÉ TECHNIQUE
{'='*80}

Construction du Graphe:
- Matrice A: 778x778 CSR parcimonieuse (nnz ~3900, parcimonie 99,5%)
- Poids des arêtes: nombre de trajets de la station i à la station j

Réduction de Dimensionnalité:
- TruncatedSVD (optimal pour matrices parcimonieuses)
- n_components=20 → ~83% de variance expliquée
- Plongement Z: 778x20

Clustering:
- K-means: k=2, silhouette=0.94, inertie minimisée
- GMM: k=2 (minima BIC/AIC), incertitude moyenne ~5%
- Convergence à travers les méthodes valide la structure

Pile Technologique:
- Python, NumPy, Pandas, SciPy
- Scikit-learn (TruncatedSVD, KMeans, GMM)
- Matplotlib, Seaborn, NetworkX
- Streamlit (tableau de bord)

{'='*80}
FIN DU RÉSUMÉ
{'='*80}

Pour une exploration interactive complète, utilisez le tableau de bord Streamlit:
    streamlit run app.py

Pour questions ou collaboration, consultez la documentation du projet.
"""
    
    return summary
