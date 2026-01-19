"""Page SVD - Analyse de réduction de dimensionnalité."""

import streamlit as st
from src.app_utils import io, explain, metrics


def show():
    """Afficher la page de réduction de dimensionnalité SVD."""
    
    st.title("🔬 Réduction de Dimensionnalité avec SVD")
    
    st.markdown(
        """
        La matrice de connectivité A (778×778) est haute-dimensionnelle et parcimonieuse. Nous utilisons 
        la **Décomposition en Valeurs Singulières (SVD)** pour projeter les stations dans un **espace latent 
        basse-dimensionnel** qui capture les principaux motifs structurels.
        """
    )
    
    # Load SVD results
    Z_svd = io.load_npy("Z_svd.npy")
    svd_metadata = io.load_json("Z_svd_metadata.json")
    svd_variance_table = io.load_csv("04_svd_variance.csv", from_tables=False)
    
    if Z_svd is None or svd_metadata is None:
        st.error(io.get_missing_files_message("SVD"))
        return
    
    # SVD overview
    st.markdown("---")
    st.header("📊 Configuration SVD")
    
    n_components = svd_metadata.get("n_components", 20)
    total_variance = svd_metadata.get("explained_variance_ratio_cumsum_final", 0.828)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🔢 Composantes (n)",
            value=n_components,
            delta="Dimensions latentes",
        )
    
    with col2:
        st.metric(
            label="📈 Variance Expliquée",
            value=f"{total_variance:.1%}",
            delta=f"avec {n_components} dims",
        )
    
    with col3:
        st.metric(
            label="📉 Dimensionnalité",
            value=f"778 → {n_components}",
            delta="Réduction de 97,4%",
        )
    
    with col4:
        st.metric(
            label="💾 Forme de l'Embedding",
            value=f"{Z_svd.shape[0]}×{Z_svd.shape[1]}",
            delta="stations × composantes",
        )
    
    # Explained variance curve
    st.markdown("---")
    st.header("📈 Courbe de la Variance Expliquée")
    
    fig_variance = io.load_figure_path("40_svd_explained_variance.png")
    if fig_variance:
        st.image(str(fig_variance), use_container_width=True)
        
        # Variance explanation
        exp = explain.get_svd_explanation("variance")
        
        tab1, tab2, tab3 = st.tabs(["📈 Ce que nous voyons", "🤔 Pourquoi c'est ainsi", "💡 Ce que cela implique"])
        
        with tab1:
            st.markdown(exp.get("what", ""))
            
            if svd_variance_table is not None:
                st.markdown("#### 📊 Variance par Composante")
                st.dataframe(
                    svd_variance_table.head(30),
                    use_container_width=True,
                    height=300,
                )
        
        with tab2:
            st.markdown(exp.get("why", ""))
        
        with tab3:
            st.markdown(exp.get("implication", ""))
    else:
        st.warning("La figure de variance expliquée n'est pas disponible.")
    
    # Why TruncatedSVD?
    st.markdown("---")
    st.header("🤔 Pourquoi TruncatedSVD (et non PCA)?")
    
    exp_method = explain.get_svd_explanation("method")
    
    with st.expander("🔍 Plongée Technique Approfondie: TruncatedSVD vs PCA"):
        st.markdown("#### 📈 Quelle est la différence?")
        st.markdown(exp_method.get("what", ""))
        
        st.markdown("#### 🤔 Pourquoi la parcimonie est-elle importante?")
        st.markdown(exp_method.get("why", ""))
        
        st.markdown("#### 💡 Meilleures pratiques")
        st.markdown(exp_method.get("implication", ""))
        
        # Code comparison
        st.markdown("#### 💻 Comparaison de Code")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**❌ PCA (ne fonctionne pas bien)**")
            st.code(
                """
from sklearn.decomposition import PCA

# Nécessite une matrice DENSE!
A_dense = A.toarray()  # 778²×8 bytes!
pca = PCA(n_components=20)
Z = pca.fit_transform(A_dense)
# Lent, consomme beaucoup de mémoire
                """,
                language="python",
            )
        
        with col2:
            st.markdown("**✅ TruncatedSVD (optimal)**")
            st.code(
                """
from sklearn.decomposition import TruncatedSVD

# Fonctionne directement sur matrice PARCIMONIEUSE
svd = TruncatedSVD(n_components=20)
Z = svd.fit_transform(A)
# Rapide, économe en mémoire
                """,
                language="python",
            )
    
    # Component interpretation
    st.markdown("---")
    st.header("🔍 Que Représentent les Composantes?")
    
    st.markdown(
        """
        <div class="insight-box">
        <strong>🧠 Intuition: "Modes" Latents du Réseau</strong><br><br>
        
        Chaque composante SVD capture un <strong>motif différent de connectivité</strong>:<br><br>
        
        • <strong>Composante 1</strong>: Force globale des moyeus (stations avec haute connectivité partout)<br>
        • <strong>Composantes 2-3</strong>: Gradients géographiques (Nord↔Sud, Est↔Ouest)<br>
        • <strong>Composantes 4-10</strong>: Structures de clusters locaux (quartiers, districts)<br>
        • <strong>Composantes 11-20</strong>: Motifs plus fins et corridors<br>
        • <strong>Au-delà de 20</strong>: Bruit, comportements idiosyncratiques des stations
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    # Show first few components if metadata available
    if svd_variance_table is not None:
        with st.expander("📊 Décomposition des 10 Premières Composantes"):
            top_components = svd_variance_table.head(10)
            
            st.markdown("**Contribution Individuelle de la Variance**")
            st.bar_chart(top_components.set_index("component")["explained_variance_ratio"])
            
            st.markdown(
                """
                <div class="warning-box">
                <strong>💡 Observation Clé</strong><br>
                La première composante seule explique une portion significative, indiquant que le réseau a 
                un <strong>mode dominant</strong> (probablement la centralité des moyeus). Les composantes suivantes 
                capturent progressivement des détails structurels plus fins.
                </div>
                """,
                unsafe_allow_html=True,
            )
    
    # Embedding quality
    st.markdown("---")
    st.header("✅ Évaluation de la Qualité de l'Embedding")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(
            """
            <div class="success-box">
            <strong>✅ Avantages de n=20</strong><br>
            • Capture ~83% de la variance<br>
            • Élimine le bruit et les idiosyncrasies<br>
            • Efficace en calcul<br>
            • Adapté au clustering<br>
            • Structure généralisable
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    with col2:
        st.markdown(
            """
            <div class="warning-box">
            <strong>⚠️ Compromis</strong><br>
            • 17% de variance perdue<br>
            • Motifs très fins ignorés<br>
            • Certaines spécificités des stations lissées<br>
            • Le choix de n est quelque peu arbitraire
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    # Key SVD takeaways
    st.markdown("---")
    st.subheader("🎯 Points Clés du SVD")
    
    st.markdown(
        """
        <div class="success-box">
        <strong>✅ Principaux Aperçus du SVD</strong><br><br>
        
        1️⃣ <strong>Structure basse-rang</strong>: Seulement 20 dimensions capturent ~83% de la variance du réseau. 
        Le graphe a une structure sous-jacente forte.<br><br>
        
        2️⃣ <strong>Décroissance rapide</strong>: Les premières composantes dominent, puis plateau rapide. 
        Suggère quelques "modes" majeurs (motifs de moyeus, corridors).<br><br>
        
        3️⃣ <strong>TruncatedSVD essentiel</strong>: La parcimonie de A rend PCA standard peu pratique. 
        TruncatedSVD optimisé pour les matrices parcimonieuses.<br><br>
        
        4️⃣ <strong>Prêt pour le clustering</strong>: L'embedding 20D (Z_svd) comprime les profils de stations 
        tout en préservant la similarité structurelle.<br><br>
        
        5️⃣ <strong>Élimination du bruit</strong>: En éliminant les composantes d'index élevé, nous filtrons 
        les idiosyncrasies spécifiques aux stations et nous concentrons sur les motifs systématiques.
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    # Next steps prompt
    st.markdown("---")
    st.markdown(
        """
        <div class="insight-box">
        <strong>➡️ Étape Suivante: Clustering K-means</strong><br>
        Maintenant que nous avons une <strong>représentation compacte 20D</strong> (Z_svd) de chaque station, 
        nous pouvons appliquer le <strong>clustering K-means</strong> pour grouper les stations par similarité fonctionnelle. 
        Combien de clusters émergent? Que représentent-ils?
        </div>
        """,
        unsafe_allow_html=True,
    )

