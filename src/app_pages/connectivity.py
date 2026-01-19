"""Page Connectivité - Analyse du réseau graphique."""

import streamlit as st
from src.app_utils import io, explain, metrics


def show():
    """Afficher la page d'analyse de connectivité/réseau."""
    
    st.title("🕸️ Analyse du Réseau et de la Connectivité")
    
    st.markdown(
        """
        Nous construisons une **matrice de connectivité A** (778×778) où `A[i,j]` = nombre de trajets 
        de la station `i` vers la station `j`. Cette matrice encode la **structure du réseau**.
        """
    )
    
    # Load connectivity matrix
    A = io.load_npz_sparse("A_data.npz")
    
    if A is None:
        st.error(io.get_missing_files_message("Connectivité"))
        return
    
    # Compute matrix statistics
    stats = metrics.compute_matrix_stats(A)
    
    # Matrix overview
    st.markdown("---")
    st.header("📊 Aperçu de la Matrice A")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🔢 Taille de la Matrice",
            value=f"{stats['N']}×{stats['N']}",
            delta=f"{stats['N']} stations",
        )
    
    with col2:
        st.metric(
            label="📌 Arêtes Non-Nulles",
            value=f"{stats['nnz']:,}",
            delta=f"{100*(1-stats['sparsity']):.2f}% rempli",
        )
    
    with col3:
        st.metric(
            label="🚫 Parcimonie",
            value=f"{stats['sparsity']:.1%}",
            delta="Très parcimonieux!",
        )
    
    with col4:
        st.metric(
            label="⚖️ Poids Total",
            value=f"{stats['total_weight']:,.0f}",
            delta="Trajets totaux",
        )
    
    # Sparsity explanation
    st.markdown("---")
    st.subheader("🔍 Pourquoi la Matrice est-elle si Parcimonieuse?")
    
    exp = explain.get_connectivity_explanation("matrix")
    
    tab1, tab2, tab3 = st.tabs(["📈 Ce que nous voyons", "🤔 Pourquoi c'est ainsi", "💡 Ce que cela implique"])
    
    with tab1:
        st.markdown(exp.get("what", ""))
        
        st.markdown(
            f"""
            <div class="insight-box">
            <strong>📊 Statistiques Rapides</strong><br>
            • La matrice a <strong>{stats['N']*stats['N']:,}</strong> connexions possibles<br>
            • Seulement <strong>{stats['nnz']:,}</strong> existent réellement ({100*(1-stats['sparsity']):.3f}%)<br>
            • Poids moyen des arêtes: <strong>{stats['avg_weight']:.1f}</strong> trajets
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    with tab2:
        st.markdown(exp.get("why", ""))
    
    with tab3:
        st.markdown(exp.get("implication", ""))
    
    # Edge weight distribution
    st.markdown("---")
    st.header("⚖️ Distribution du Poids des Arêtes")
    
    fig_weights = io.load_figure_path("20_A_weight_distribution.png")
    if fig_weights:
        st.image(str(fig_weights), use_container_width=True)
        
        st.markdown(
            """
            <div class="success-box">
            <strong>📊 Interprétation</strong><br>
            La distribution est <strong>fortement asymétrique vers la droite</strong>: la plupart des arêtes 
            ont des poids faibles (peu de trajets), tandis qu'un petit nombre d'arêtes portent un trafic très élevé 
            (corridors principaux). C'est typique des réseaux de mobilité urbaine.
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.warning("La figure de distribution des poids des arêtes n'est pas disponible.")
    
    # Degree distribution
    st.markdown("---")
    st.header("🎯 Distribution des Degrés")
    
    fig_degrees = io.load_figure_path("21_A_degree_distribution.png")
    if fig_degrees:
        st.image(str(fig_degrees), use_container_width=True)
        
        # Degree stats
        st.markdown("### 📊 Statistiques des Degrés")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Degré Sortant (Départs)**")
            st.metric("Moyenne", f"{stats['out_degree_mean']:.1f}")
            st.metric("Médiane", f"{stats['out_degree_median']:.1f}")
            st.metric("Maximum", f"{stats['out_degree_max']:.0f}")
        
        with col2:
            st.markdown("**Degré Entrant (Arrivées)**")
            st.metric("Moyenne", f"{stats['in_degree_mean']:.1f}")
            st.metric("Médiane", f"{stats['in_degree_median']:.1f}")
            st.metric("Maximum", f"{stats['in_degree_max']:.0f}")
        
        # Degree explanation
        with st.expander("🔍 Analyse de la Distribution des Degrés"):
            exp = explain.get_connectivity_explanation("degrees")
            
            st.markdown("#### 📈 Ce que nous voyons")
            st.markdown(exp.get("what", ""))
            
            st.markdown("#### 🤔 Pourquoi c'est ainsi")
            st.markdown(exp.get("why", ""))
            
            st.markdown("#### 💡 Ce que cela implique")
            st.markdown(exp.get("implication", ""))
    else:
        st.warning("La figure de distribution des degrés n'est pas disponible.")
    
    # Geographic visualization
    st.markdown("---")
    st.header("🗺️ Visualisation Géographique du Réseau")
    
    fig_geo = io.load_figure_path("30_graph_geo_top_edges.png")
    if fig_geo:
        st.image(str(fig_geo), use_container_width=True)
        
        st.markdown(
            """
            <div class="warning-box">
            <strong>ℹ️ Remarque sur la Visualisation</strong><br>
            Cette carte affiche seulement les <strong>0,5% d'arêtes les plus fortes</strong> pour éviter le surcharge. 
            Celles-ci représentent les corridors de trajets les plus fréquents du réseau.
            </div>
            """,
            unsafe_allow_html=True,
        )
        
        # Geographic explanation
        with st.expander("🔍 Analyse de la Structure Géographique"):
            exp = explain.get_connectivity_explanation("graph_geo")
            
            st.markdown("#### 📈 Ce que nous voyons")
            st.markdown(exp.get("what", ""))
            
            st.markdown("#### 🤔 Pourquoi c'est ainsi")
            st.markdown(exp.get("why", ""))
            
            st.markdown("#### 💡 Ce que cela implique")
            st.markdown(exp.get("implication", ""))
    else:
        st.info("La visualisation géographique n'est pas disponible. Exécutez `python scripts/03_graph_visualization.py`")
    
    # Key connectivity takeaways
    st.markdown("---")
    st.subheader("🎯 Points Clés de la Structure du Réseau")
    
    st.markdown(
        """
        <div class="success-box">
        <strong>✅ Principaux Aperçus de l'Analyse Réseau</strong><br><br>
        
        1️⃣ <strong>Parcimonie extrême</strong>: 99,5% des connexions possibles n'existent pas. 
        Les utilisateurs préfèrent fortement les trajets courts entre stations proches.<br><br>
        
        2️⃣ <strong>Structure en moyeu et rayon</strong>: Peu de moyeus avec un degré très élevé (>300 connexions), 
        beaucoup de stations locales avec un degré modéré (50-150).<br><br>
        
        3️⃣ <strong>Hétérogénéité des poids</strong>: Les poids des arêtes s'étendent sur plusieurs ordres de magnitude 
        (1 à des milliers de trajets), reflétant l'importance des corridors.<br><br>
        
        4️⃣ <strong>Clustering géographique</strong>: Les arêtes fortes forment des corridors le long des axes urbains majeurs 
        (ponts de la Tamise, rues principales).<br><br>
        
        5️⃣ <strong>Hiérarchie fonctionnelle</strong>: Les moyeus (stations, parcs, quartiers commerciaux) agissent comme 
        des ancres de réseau, connectant plusieurs clusters locaux.
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    # Next steps prompt
    st.markdown("---")
    st.markdown(
        """
        <div class="insight-box">
        <strong>➡️ Étape Suivante: Réduction de Dimensionnalité (SVD)</strong><br>
        La matrice 778×778 est <strong>trop haute-dimensionnelle</strong> pour le clustering direct. 
        Nous utiliserons la <strong>Décomposition en Valeurs Singulières (SVD)</strong> pour la compresser dans 
        un plongement basse-dimensionnel tout en préservant la plupart de la structure.
        </div>
        """,
        unsafe_allow_html=True,
    )
