"""Page K-means - Analyse du clustering."""

import streamlit as st
import pandas as pd
from src.app_utils import io, explain, metrics


def show():
    """Afficher la page de clustering K-means."""
    
    st.title("🎯 Clustering K-means")
    
    st.markdown(
        """
        Avec les stations intégrées dans un espace latent 20D (issu de la SVD), nous appliquons le **clustering K-means** 
        pour grouper les stations par **similarité fonctionnelle**. L'objectif: découvrir les typologies naturelles de stations.
        """
    )
    
    # Load K-means results
    kmeans_labels = io.load_csv("kmeans_labels.csv")
    kmeans_metrics_table = io.load_csv("05_kmeans_metrics.csv", from_tables=False)
    
    if kmeans_labels is None:
        st.error(io.get_missing_files_message("K-means"))
        return
    
    # K-means overview
    st.markdown("---")
    st.header("📊 Aperçu des Résultats du Clustering")
    
    # Compute cluster summary
    cluster_summary = metrics.summarize_clustering(kmeans_labels["cluster"].values)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="🎯 K Optimal",
            value="2",
            delta="Dichotomie fonctionnelle",
        )
    
    with col2:
        st.metric(
            label="✨ Score Silhouette",
            value="~0.94",
            delta="Excellente séparation",
        )
    
    with col3:
        st.metric(
            label="🏷️ Stations Classées",
            value=len(kmeans_labels),
            delta="Toutes les stations classifiées",
        )
    
    # Cluster sizes
    st.markdown("---")
    st.subheader("📊 Tailles des Clusters")
    
    st.dataframe(cluster_summary, use_container_width=True)
    
    st.markdown(
        """
        <div class="insight-box">
        <strong>💡 Interprétation</strong><br>
        Les deux clusters ont des tailles différentes, suggérant des <strong>rôles fonctionnels asymétriques</strong>: 
        un cluster représente probablement des <strong>hubs</strong> (moins de stations, haute connectivité), 
        l'autre des <strong>stations locales</strong> (plus nombreuses, connectivité plus faible).
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    # Elbow & Silhouette analysis
    st.markdown("---")
    st.header("🔍 Comment Avons-Nous Choisi K=2?")
    
    st.markdown(
        """
        Nous avons évalué plusieurs valeurs de K en utilisant deux critères: **l'inertie** (méthode du coude) 
        et le **score silhouette** (qualité du cluster).
        """
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_elbow = io.load_figure_path("50_kmeans_elbow.png")
        if fig_elbow:
            st.subheader("📉 Courbe du Coude (Inertie)")
            st.image(str(fig_elbow), use_container_width=True)
            st.caption("L'inertie diminue avec K, mais rendements décroissants après K=2")
    
    with col2:
        fig_silhouette = io.load_figure_path("51_kmeans_silhouette.png")
        if fig_silhouette:
            st.subheader("📈 Score Silhouette")
            st.image(str(fig_silhouette), use_container_width=True)
            st.caption("Le silhouette atteint un pic à K=2, indiquant une séparation optimale")
    
    # Choice explanation
    if fig_elbow or fig_silhouette:
        with st.expander("🔍 Analyse Détaillée de la Sélection de K"):
            exp = explain.get_kmeans_explanation("choice")
            
            st.markdown("#### 📈 Ce qu'on voit")
            st.markdown(exp.get("what", ""))
            
            st.markdown("#### 🤔 Pourquoi K=2 émerge")
            st.markdown(exp.get("why", ""))
            
            st.markdown("#### 💡 Ce que ça implique")
            st.markdown(exp.get("implication", ""))
            
            if kmeans_metrics_table is not None:
                st.markdown("#### 📊 Tableau des Métriques")
                st.dataframe(kmeans_metrics_table, use_container_width=True)
    
    # Silhouette quality deep dive
    st.markdown("---")
    st.header("✨ Qualité du Clustering: Silhouette ≈ 0.94")
    
    exp_quality = explain.get_kmeans_explanation("quality")
    
    tab1, tab2, tab3 = st.tabs(["📈 Ce que ça signifie", "🤔 Pourquoi si élevé", "💡 Implications"])
    
    with tab1:
        st.markdown(exp_quality.get("what", ""))
        
        st.markdown(
            """
            <div class="success-box">
            <strong>📊 Interprétation du Score Silhouette</strong><br>
            • <strong>1.0</strong>: Séparation parfaite (clusters très éloignés, très compacts)<br>
            • <strong>0.7-1.0</strong>: Excellente séparation<br>
            • <strong>0.5-0.7</strong>: Bonne séparation<br>
            • <strong>0.25-0.5</strong>: Séparation faible<br>
            • <strong>&lt;0.25</strong>: Clustering médiocre ou arbitraire<br><br>
            Notre score de <strong>~0.94</strong> est <strong>exceptionnel</strong>, 
            indiquant des frontières fonctionnelles très claires.
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    with tab2:
        st.markdown(exp_quality.get("why", ""))
    
    with tab3:
        st.markdown(exp_quality.get("implication", ""))
    
    # Geographic visualization
    st.markdown("---")
    st.header("🗺️ Distribution Spatiale des Clusters")
    
    fig_map = io.load_figure_path("52_kmeans_clusters_map.png")
    if fig_map:
        st.image(str(fig_map), use_container_width=True)
        
        # Map explanation
        with st.expander("🔍 Interprétation Géographique"):
            exp_map = explain.get_kmeans_explanation("map")
            
            st.markdown("#### 📈 Ce qu'on voit")
            st.markdown(exp_map.get("what", ""))
            
            st.markdown("#### 🤔 Pourquoi ce modèle")
            st.markdown(exp_map.get("why", ""))
            
            st.markdown("#### 💡 Ce que ça révèle")
            st.markdown(exp_map.get("implication", ""))
    else:
        st.warning("La carte des clusters n'est pas disponible.")
    
    # Cluster profiles (if station data available)
    st.markdown("---")
    st.header("📋 Profils des Clusters")
    
    stations = io.load_csv("stations_enriched.csv")
    if stations is not None and "cluster" in kmeans_labels.columns:
        # Merge labels with stations
        stations_with_clusters = stations.merge(
            kmeans_labels[["index", "cluster"]], on="index", how="left"
        )
        
        st.markdown("#### 🔍 Exemples de Stations par Cluster")
        
        for cluster_id in sorted(stations_with_clusters["cluster"].dropna().unique()):
            with st.expander(f"📍 Exemples de Stations - Cluster {int(cluster_id)}"):
                cluster_stations = stations_with_clusters[
                    stations_with_clusters["cluster"] == cluster_id
                ]
                
                # Sort by total degree if available (or just show first 20)
                if "out_degree" in cluster_stations.columns:
                    cluster_stations = cluster_stations.sort_values("out_degree", ascending=False)
                
                st.dataframe(
                    cluster_stations[["station_id", "station_name", "latitude", "longitude"]].head(20),
                    use_container_width=True,
                    height=300,
                )
    
    # Key K-means takeaways
    st.markdown("---")
    st.subheader("🎯 Points Clés du K-means")
    
    st.markdown(
        """
        <div class="success-box">
        <strong>✅ Principaux Aperçus du Clustering K-means</strong><br><br>
        
        1️⃣ <strong>Dichotomie claire (K=2)</strong>: La structure du réseau est fondamentalement binaire: 
        hubs vs locales, centres vs périphérie.<br><br>
        
        2️⃣ <strong>Séparation exceptionnelle (silhouette ~0.94)</strong>: Les clusters sont très distincts 
        dans l'espace latent, indiquant une forte différenciation fonctionnelle.<br><br>
        
        3️⃣ <strong>Fonctionnel > Géographique</strong>: Le clustering est guidé par les <strong>modèles de 
        connectivité</strong>, pas seulement la proximité géographique. Les hubs existent dans plusieurs quartiers.<br><br>
        
        4️⃣ <strong>Structure polycentrique</strong>: La forme urbaine multi-centrée de Londres se reflète 
        dans la distribution des hubs à travers plusieurs nœuds (Westminster, City, Canary Wharf).<br><br>
        
        5️⃣ <strong>Robuste et stable</strong>: Un silhouette élevé signifie que le clustering n'est pas 
        sensible à l'initialisation ou aux changements de paramètres mineurs.<br><br>
        
        6️⃣ <strong>Pertinence opérationnelle</strong>: Les deux clusters ont des besoins de gestion différents: 
        les hubs nécessitent une capacité élevée et un rééquilibrage fréquent, les locales sont plus stables.
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    # Next steps prompt
    st.markdown("---")
    st.markdown(
        """
        <div class="insight-box">
        <strong>➡️ Étape Suivante: Modèle de Mélange Gaussien (GMM)</strong><br>
        K-means nous donne des <strong>assignations dures</strong> (chaque station appartient à exactement un cluster). 
        Le <strong>GMM</strong> fournit une <strong>perspective probabiliste</strong>: 
        quelle est notre certitude concernant chaque assignation? Y a-t-il des stations "limites"?
        </div>
        """,
        unsafe_allow_html=True,
    )
