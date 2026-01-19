"""Page EDA - Analyse Exploratoire des Données."""

import streamlit as st
from src.app_utils import io, explain


def show():
    """Afficher la page EDA."""
    
    st.title("📊 Analyse Exploratoire des Données")
    
    st.markdown(
        """
        La première étape de notre analyse explore les **modèles d'utilisation**, la **dynamique temporelle**, 
        et la **popularité des stations** à partir des données de trajets bruts.
        """
    )
    
    # Vérifier la disponibilité des figures
    figs_available = io.get_available_figures()
    
    # Distribution des durées
    st.markdown("---")
    st.header("⏱️ Distribution des Durées de Trajet")
    
    fig_path = io.load_figure_path("01_duration_distribution.png")
    if fig_path:
        st.image(str(fig_path), use_container_width=True)
        
        # Onglets d'explication
        exp = explain.get_eda_explanation("duration")
        tab1, tab2, tab3 = st.tabs(["📈 Ce qu'on voit", "🤔 Pourquoi c'est comme ça", "💡 Ce que ça implique"])
        
        with tab1:
            st.markdown(exp.get("what", ""))
        
        with tab2:
            st.markdown(exp.get("why", ""))
        
        with tab3:
            st.markdown(exp.get("implication", ""))
    else:
        st.warning(io.get_missing_files_message("EDA"))
    
    # Modèles temporels
    st.markdown("---")
    st.header("🕐 Modèles d'Utilisation Temporelle")
    
    st.markdown(
        """
        Comprendre **quand** les gens utilisent les vélos révèle la fonction principale du système.
        """
    )
    
    # Afficher les figures temporelles disponibles en colonnes
    col1, col2 = st.columns(2)
    
    with col1:
        fig_hour = io.load_figure_path("02_trips_by_hour.png")
        if fig_hour:
            st.subheader("Trajets par Heure")
            st.image(str(fig_hour), use_container_width=True)
        
        fig_heatmap = io.load_figure_path("04_heatmap_day_hour.png")
        if fig_heatmap:
            st.subheader("Carte Thermique Jour × Heure")
            st.image(str(fig_heatmap), use_container_width=True)
    
    with col2:
        fig_day = io.load_figure_path("03_trips_by_dayofweek.png")
        if fig_day:
            st.subheader("Trajets par Jour de la Semaine")
            st.image(str(fig_day), use_container_width=True)
    
    # Explication temporelle
    if fig_hour or fig_day or fig_heatmap:
        with st.expander("🔍 Analyse Temporelle Détaillée"):
            exp = explain.get_eda_explanation("temporal")
            
            st.markdown("#### 📈 Ce qu'on voit")
            st.markdown(exp.get("what", ""))
            
            st.markdown("#### 🤔 Pourquoi c'est comme ça")
            st.markdown(exp.get("why", ""))
            
            st.markdown("#### 💡 Ce que ça implique")
            st.markdown(exp.get("implication", ""))
    
    # Popularité des stations
    st.markdown("---")
    st.header("📍 Popularité des Stations et Hubs")
    
    st.markdown(
        """
        Certaines stations gèrent **beaucoup plus de trafic** que d'autres. Cette hétérogénéité 
        façonne la structure du réseau.
        """
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_start = io.load_figure_path("05_top_start_stations.png")
        if fig_start:
            st.subheader("🚀 Stations de Départ Principales")
            st.image(str(fig_start), use_container_width=True)
    
    with col2:
        fig_end = io.load_figure_path("06_top_end_stations.png")
        if fig_end:
            st.subheader("🎯 Stations d'Arrivée Principales")
            st.image(str(fig_end), use_container_width=True)
    
    # Explication des stations
    if fig_start or fig_end:
        with st.expander("🔍 Analyse de l'Hétérogénéité des Stations"):
            exp = explain.get_eda_explanation("stations")
            
            st.markdown("#### 📈 Ce qu'on voit")
            st.markdown(exp.get("what", ""))
            
            st.markdown("#### 🤔 Pourquoi c'est comme ça")
            st.markdown(exp.get("why", ""))
            
            st.markdown("#### 💡 Ce que ça implique")
            st.markdown(exp.get("implication", ""))
    
    # Afficher le tableau des statistiques d'utilisation des stations si disponible
    st.markdown("---")
    st.subheader("📊 Statistiques d'Utilisation des Stations")
    
    station_usage = io.load_csv("station_usage.csv", from_tables=True)
    if station_usage is not None:
        st.dataframe(
            station_usage.head(20),
            use_container_width=True,
            height=400,
        )
        
        st.caption("💡 Top 20 stations par utilisation totale (nombre de départs + arrivées)")
    else:
        st.info("Tableau d'utilisation des stations non disponible. Générez-le avec `python scripts/01_eda_q1.py`")
    
    # Key EDA takeaways
    st.markdown("---")
    st.subheader("🎯 Points Clés de l'EDA")
    
    st.markdown(
        """
        <div class="success-box">
        <strong>✅ Principaux Aperçus de l'EDA</strong><br><br>
        
        1️⃣ <strong>Trajets urbains courts</strong>: Durée médiane ~12 minutes, 
        indiquant une utilisation utilitaire (navette, petits trajets)<br><br>
        
        2️⃣ <strong>Modèle de navetteur clair</strong>: Pics matin (8h-9h) et soir (17h-18h), 
        usage jours de semaine > week-end<br><br>
        
        3️⃣ <strong>Dominance des hubs</strong>: Top 20 stations concentrent une part significative du trafic 
        (Hyde Park Corner, Waterloo, King's Cross)<br><br>
        
        4️⃣ <strong>Inégalité spatiale</strong>: Les stations du centre de Londres bien plus actives que la périphérie<br><br>
        
        5️⃣ <strong>Distribution selon une loi de puissance</strong>: L'utilisation des stations suit une distribution 
        à longue traîne (peu très populaires, beaucoup modérée/faible)
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    # Next steps prompt
    st.markdown("---")
    st.markdown(
        """
        <div class="insight-box">
        <strong>➡️ Étape Suivante: Réseau & Connectivité</strong><br>
        Maintenant que nous comprenons les <em>modèles d'utilisation</em>, construisons le <strong>graphe de connectivité</strong> 
        pour analyser la structure du réseau: quelles stations sont connectées, quelle est la parcimonie du réseau, 
        et où sont les hubs?
        </div>
        """,
        unsafe_allow_html=True,
    )
