"""Page d'accueil - Aperçu du projet et métriques clés."""

import streamlit as st
from src.app_utils import io


def show():
    """Afficher la page d'accueil."""
    
    # En-tête principal
    st.markdown('<h1 class="main-header">🚲 Analyse du Réseau de Vélos à Londres</h1>', unsafe_allow_html=True)
    
    st.markdown(
        """
        <div class="success-box">
        <strong>🎯 Objectif du Projet</strong><br>
        Analyse approfondie du réseau <strong>Santander Cycles</strong> à Londres en utilisant la théorie 
        des graphes, la réduction de dimensionnalité et l'apprentissage automatique pour comprendre 
        la structure spatiale et fonctionnelle.
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    # Section des chiffres clés
    st.markdown("---")
    st.subheader("📊 Chiffres Clés")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🗓️ Période d'Étude",
            value="35 jours",
            delta="15 août - 19 septembre 2017",
        )
    
    with col2:
        st.metric(
            label="🚴 Total de Trajets",
            value="1 046 982",
            delta="~30k trajets/jour",
        )
    
    with col3:
        st.metric(
            label="📍 Stations",
            value="778",
            delta="Dans le Grand Londres",
        )
    
    with col4:
        st.metric(
            label="⏱️ Durée Médiane",
            value="~12 min",
            delta="Trajets urbains courts",
        )
    
    # Vue d'ensemble du pipeline
    st.markdown("---")
    st.subheader("🔄 Pipeline d'Analyse")
    
    st.markdown(
        """
        Notre analyse suit un pipeline structuré allant des données brutes aux insights :
        """
    )
    
    pipeline_steps = [
        ("1️⃣", "**Analyse Exploratoire (EDA)**", "Comprendre les modèles d'utilisation, la dynamique temporelle et la popularité des stations"),
        ("2️⃣", "**Construction du Réseau**", "Construire la matrice de connectivité A (778×778) à partir des données de trajets"),
        ("3️⃣", "**Analyse du Graphe**", "Analyser la structure du réseau : parcimonie, distribution des degrés, hubs"),
        ("4️⃣", "**Réduction de Dimensionnalité (SVD)**", "Compresser le graphe à 20 dimensions latentes (~83% de variance)"),
        ("5️⃣", "**Clustering K-means**", "Identifier les groupes fonctionnels de stations (k=2 : hubs vs locales, silhouette ~0.94)"),
        ("6️⃣", "**Mélange Gaussien**", "Clustering probabiliste avec quantification de l'incertitude"),
        ("7️⃣", "**Insights et Recommandations**", "Implications opérationnelles et conclusions stratégiques"),
    ]
    
    for icon, title, desc in pipeline_steps:
        st.markdown(
            f"""
            <div style="background: #f8f9fa; padding: 1rem; border-radius: 8px; margin: 0.5rem 0;">
                <strong>{icon} {title}</strong><br>
                <span style="color: #666;">{desc}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    # Aperçu des découvertes clés
    st.markdown("---")
    st.subheader("💡 Aperçu des Découvertes Clés")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(
            """
            <div class="insight-box">
            <strong>🎯 Dichotomie Fonctionnelle</strong><br>
            Le réseau se divise clairement en <strong>2 clusters fonctionnels</strong> : 
            des hubs centraux (haute connectivité) vs des stations locales (résidentielles). 
            Un score de silhouette de <strong>0.94</strong> indique une excellente séparation.
            </div>
            """,
            unsafe_allow_html=True,
        )
        
        st.markdown(
            """
            <div class="insight-box">
            <strong>🕸️ Structure Parcimonieuse</strong><br>
            Une parcimonie de matrice de <strong>99.5%</strong> : les utilisateurs préfèrent 
            les trajets courts entre stations proches. Le réseau est localement dense mais globalement épars.
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    with col2:
        st.markdown(
            """
            <div class="insight-box">
            <strong>⏰ Modèle de Navetteur</strong><br>
            Des pics clairs <strong>matin (8-9h) et soir (17-18h)</strong> indiquent 
            une utilisation dominante de navettage. Les jours de semaine sont nettement plus actifs que les week-ends.
            </div>
            """,
            unsafe_allow_html=True,
        )
        
        st.markdown(
            """
            <div class="insight-box">
            <strong>📉 Structure Bas-Rang</strong><br>
            Seulement <strong>20 composantes SVD capturent ~83%</strong> de la variance du réseau, 
            révélant une structure sous-jacente bas-rang dominée par les corridors majeurs et les hubs.
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    # Vérification de la disponibilité des données
    st.markdown("---")
    st.subheader("📂 Disponibilité des Données")
    
    with st.expander("🔍 Vérifier les fichiers et figures disponibles"):
        available_figs = io.get_available_figures()
        
        categories = {
            "📊 Figures EDA": ["eda_duration", "eda_hour", "eda_day", "eda_heatmap", "eda_start", "eda_end"],
            "🕸️ Figures Réseau": ["graph_weights", "graph_degrees", "graph_geo"],
            "🔬 Figures SVD": ["svd_variance"],
            "🎯 Figures K-means": ["kmeans_elbow", "kmeans_silhouette", "kmeans_map"],
            "📈 Figures GMM": ["gmm_criteria", "gmm_uncertainty"],
        }
        
        for category, fig_keys in categories.items():
            st.markdown(f"**{category}**")
            status_icons = []
            for key in fig_keys:
                icon = "✅" if available_figs.get(key, False) else "❌"
                status_icons.append(f"{icon} {key}")
            st.markdown(" | ".join(status_icons))
            st.markdown("")
        
        # Vérifier les fichiers de données clés
        st.markdown("**📦 Fichiers de Données Clés**")
        data_files = {
            "A_data.npz": io.load_npz_sparse("A_data.npz") is not None,
            "Z_svd.npy": io.load_npy("Z_svd.npy") is not None,
            "kmeans_labels.csv": io.load_csv("kmeans_labels.csv") is not None,
            "gmm_labels.csv": io.load_csv("gmm_labels.csv") is not None,
            "stations_enriched.csv": io.load_csv("stations_enriched.csv") is not None,
        }
        
        data_status = []
        for name, exists in data_files.items():
            icon = "✅" if exists else "❌"
            data_status.append(f"{icon} {name}")
        st.markdown(" | ".join(data_status))
    
    # Invite de navigation
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
        border-radius: 10px; color: white;">
        <h3 style="color: white;">👈 Prêt à explorer ?</h3>
        <p>Utilisez la barre latérale pour naviguer dans chaque chapitre de l'analyse.</p>
        <p><strong>Commencez par "📊 Analyse Exploratoire" pour comprendre les modèles de données brutes !</strong></p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    # Info de pied de page
    st.markdown("---")
    st.markdown(
        """
        <small>
        <strong>ℹ️ À propos de ce tableau de bord</strong><br>
        Ce tableau de bord interactif présente une analyse complète du réseau de partage de vélos à Londres. 
        Tous les chiffres et résultats sont pré-calculés par le pipeline d'analyse. Le tableau de bord fournit 
        des explications détaillées pour chaque visualisation et métrique.
        </small>
        """,
        unsafe_allow_html=True,
    )
