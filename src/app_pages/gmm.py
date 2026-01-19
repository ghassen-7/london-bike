"""Page GMM - Analyse du modèle de mélange gaussien."""

import streamlit as st
import numpy as np
from src.app_utils import io, explain, metrics


def show():
    """Afficher la page de clustering GMM (Modèle de Mélange Gaussien)."""
    
    st.title("📈 Modèle de Mélange Gaussien (GMM)")
    
    st.markdown(
        """
        Les **Modèles de Mélange Gaussiens** fournissent une vue <strong>probabiliste</strong> du clustering. 
        Au lieu d'assignations dures, le GMM estime la **probabilité** que chaque station appartienne 
        à chaque cluster. Cela révèle l'**incertitude** et les **cas limites**.
        """
    )
    
    # Load GMM results
    gmm_labels = io.load_csv("gmm_labels.csv")
    gmm_responsibilities = io.load_npy("gmm_responsibilities.npy")
    gmm_metrics_table = io.load_csv("06_gmm_metrics.csv", from_tables=False)
    
    if gmm_labels is None or gmm_responsibilities is None:
        st.error(io.get_missing_files_message("GMM"))
        return
    
    # GMM overview
    st.markdown("---")
    st.header("📊 Aperçu des Résultats GMM")
    
    n_components = gmm_responsibilities.shape[1] if gmm_responsibilities is not None else 2
    max_probs = np.max(gmm_responsibilities, axis=1)
    avg_confidence = float(np.mean(max_probs))
    uncertain_stations = np.sum(max_probs < 0.90)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🎯 Composantes (K)",
            value=n_components,
            delta="Optimal via BIC/AIC",
        )
    
    with col2:
        st.metric(
            label="🎲 Confiance Moyenne",
            value=f"{avg_confidence:.2%}",
            delta="Certitude très élevée",
        )
    
    with col3:
        st.metric(
            label="❓ Stations Incertaines",
            value=uncertain_stations,
            delta=f"prob < 90% ({100*uncertain_stations/len(max_probs):.1f}%)",
        )
    
    with col4:
        st.metric(
            label="🏷️ Stations",
            value=len(gmm_labels),
            delta="Toutes classifiées",
        )
    
    # BIC/AIC criteria
    st.markdown("---")
    st.header("🔍 Sélection du Modèle: BIC & AIC")
    
    st.markdown(
        """
        **BIC** (Bayesian Information Criterion) et **AIC** (Akaike Information Criterion) 
        sont des critères statistiques qui équilibrent l'ajustement du modèle vs la complexité. Valeurs plus basses = meilleur modèle.
        """
    )
    
    fig_criteria = io.load_figure_path("60_gmm_bic_aic.png")
    if fig_criteria:
        st.image(str(fig_criteria), use_container_width=True)
        
        # Criteria explanation
        exp = explain.get_gmm_explanation("criteria")
        
        tab1, tab2, tab3 = st.tabs(["📈 Ce qu'on voit", "🤔 Pourquoi K=2", "💡 Implications"])
        
        with tab1:
            st.markdown(exp.get("what", ""))
            
            if gmm_metrics_table is not None:
                st.markdown("#### 📊 Tableau des Métriques GMM")
                st.dataframe(gmm_metrics_table, use_container_width=True)
        
        with tab2:
            st.markdown(exp.get("why", ""))
        
        with tab3:
            st.markdown(exp.get("implication", ""))
    else:
        st.warning("La figure BIC/AIC n'est pas disponible.")
    
    # Uncertainty map
    st.markdown("---")
    st.header("🗺️ Carte d'Incertitude")
    
    st.markdown(
        """
        La **carte d'incertitude** visualise `1 - max(probabilité)` pour chaque station. 
        Les stations avec une incertitude élevée (couleur plus foncée) se situent près des frontières des clusters.
        """
    )
    
    fig_uncertainty = io.load_figure_path("61_gmm_clusters_uncertainty_map.png")
    if fig_uncertainty:
        st.image(str(fig_uncertainty), use_container_width=True)
        
        # Uncertainty analysis
        uncertainty = metrics.compute_gmm_uncertainty(gmm_responsibilities)
        
        st.markdown("### 📊 Distribution de l'Incertitude")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Incertitude Médiane",
                f"{np.median(uncertainty):.3f}",
                delta="Très faible",
            )
        
        with col2:
            st.metric(
                "95e Percentile",
                f"{np.quantile(uncertainty, 0.95):.3f}",
                delta="La plupart des stations confiantes",
            )
        
        with col3:
            st.metric(
                "Incertitude Max",
                f"{np.max(uncertainty):.3f}",
                delta="Station la plus ambiguë",
            )
        
        # Uncertainty explanation
        with st.expander("🔍 Analyse Détaillée de l'Incertitude"):
            exp_unc = explain.get_gmm_explanation("uncertainty")
            
            st.markdown("#### 📈 Ce qu'on voit")
            st.markdown(exp_unc.get("what", ""))
            
            st.markdown("#### 🤔 Pourquoi si peu d'incertitude")
            st.markdown(exp_unc.get("why", ""))
            
            st.markdown("#### 💡 Ce que ça implique")
            st.markdown(exp_unc.get("implication", ""))
    else:
        st.warning("La carte d'incertitude n'est pas disponible.")
    
    # Responsibilities distribution
    st.markdown("---")
    st.header("🎲 Aperçu de la Distribution des Probabilités")
    
    if gmm_responsibilities is not None:
        st.markdown(
            """
            Examinons la **matrice de responsabilité** (probabilités) pour un échantillon de stations:
            """
        )
        
        # Show first 20 stations as example
        sample_size = min(20, len(gmm_responsibilities))
        sample_indices = np.random.choice(len(gmm_responsibilities), sample_size, replace=False)
        sample_resp = gmm_responsibilities[sample_indices]
        
        # Create DataFrame
        if gmm_labels is not None:
            sample_stations = gmm_labels.iloc[sample_indices].copy()
            for k in range(n_components):
                sample_stations[f"P(Cluster {k})"] = sample_resp[:, k]
            
            display_cols = ["station_id"] if "station_id" in sample_stations.columns else []
            display_cols += [f"P(Cluster {k})" for k in range(n_components)]
            display_cols += ["cluster"] if "cluster" in sample_stations.columns else []
            
            st.dataframe(
                sample_stations[display_cols],
                use_container_width=True,
                height=400,
            )
            
            st.caption("💡 Notez comment la plupart des probabilités sont très proches de 0 ou 1 (confiance élevée).")
    
    # GMM vs K-means comparison
    st.markdown("---")
    st.header("⚖️ GMM vs K-means: Quelle est la Différence?")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(
            """
            <div class="insight-box">
            <strong>🎯 K-means (Clustering Dur)</strong><br>
            • Chaque station assignée à <strong>un</strong> cluster<br>
            • Déterministe (pas de probabilités)<br>
            • Rapide et simple<br>
            • Suppose des clusters sphériques<br>
            • Bon pour les frontières claires
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    with col2:
        st.markdown(
            """
            <div class="insight-box">
            <strong>📈 GMM (Clustering Souple)</strong><br>
            • Chaque station a une <strong>probabilité</strong> pour chaque cluster<br>
            • Probabiliste (quantification de l'incertitude)<br>
            • Plus lent, plus complexe<br>
            • Suppose des distributions gaussiennes<br>
            • Bon pour les clusters qui se chevauchent
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    st.markdown(
        """
        <div class="warning-box">
        <strong>🔍 Dans Notre Cas</strong><br>
        GMM et K-means <strong>convergent vers le même résultat</strong> (K=2, mêmes assignations). 
        Cela confirme que la structure est <strong>discrète</strong> (binaire), pas continue. 
        La confiance élevée (faible incertitude) signifie que GMM n'apporte pas beaucoup de valeur ici—K-means est suffisant.
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    # When is GMM useful?
    st.markdown("---")
    st.header("🤔 Quand GMM est-il Plus Utile?")
    
    with st.expander("📚 Cas d'Usage pour GMM"):
        st.markdown(
            """
            GMM brille quand:
            
            1️⃣ **Clusters qui se chevauchent**: Quand les frontières des clusters sont floues (par ex., stations avec 
            des caractéristiques mixtes hub/local).
            
            2️⃣ **L'incertitude compte**: Quand vous devez savoir quelles assignations sont confiantes vs questionables 
            (par ex., pour des interventions ciblées).
            
            3️⃣ **Estimation de densité**: GMM peut modéliser la distribution de probabilité sous-jacente, 
            utile pour la détection d'anomalies.
            
            4️⃣ **Assignations souples**: Quand les tâches en aval bénéficient des probabilités (par ex., moyennes pondérées).
            
            5️⃣ **Sélection de modèle**: BIC/AIC fournissent des critères principiés pour choisir K.
            
            ---
            
            **Dans notre réseau**, la structure est si nette que GMM confirme plutôt qu'il n'étend 
            les résultats de K-means. C'est en fait une bonne nouvelle: cela signifie que la dichotomie fonctionnelle est 
            **robuste** à travers les méthodes.
            """
        )
    
    # Key GMM takeaways
    st.markdown("---")
    st.subheader("🎯 Points Clés du GMM")
    
    st.markdown(
        """
        <div class="success-box">
        <strong>✅ Principaux Aperçus de l'Analyse GMM</strong><br><br>
        
        1️⃣ <strong>Confirme K=2</strong>: BIC et AIC minimisent tous deux à K=2, 
        validant le choix de K-means.<br><br>
        
        2️⃣ <strong>Incertitude très faible</strong>: Confiance moyenne ~{:.0%}, 
        indiquant une <strong>structure discrète</strong> (frontières claires).<br><br>
        
        3️⃣ <strong>Peu de stations limites</strong>: Presque toutes les stations ont une probabilité >90% 
        pour leur cluster assigné. Pas de "zone de transition" floue.<br><br>
        
        4️⃣ <strong>GMM = excessif ici</strong>: Pour ce jeu de données, K-means est suffisant. 
        GMM ne révèle pas de complexité cachée car il n'y en a pas.<br><br>
        
        5️⃣ <strong>Validation méthodologique</strong>: La convergence à travers les méthodes 
        (K-means, GMM, BIC, AIC) renforce la confiance dans la structure binaire.<br><br>
        
        6️⃣ <strong>Le réseau est unimodal par cluster</strong>: Chaque cluster est bien décrit 
        par une seule gaussienne, aucune sous-structure détectée.
        </div>
        """.format(avg_confidence),
        unsafe_allow_html=True,
    )
    
    # Next steps prompt
    st.markdown("---")
    st.markdown(
        """
        <div class="insight-box">
        <strong>➡️ Étape Suivante: Conclusions & Aperçus</strong><br>
        Nous avons complété le pipeline d'analyse complet. Il est temps de synthétiser: 
        <strong>Qu'avons-nous appris?</strong> Quelles sont les <strong>implications opérationnelles</strong>? 
        Quelles sont les <strong>limitations</strong> et les <strong>directions futures</strong>?
        </div>
        """,
        unsafe_allow_html=True,
    )
