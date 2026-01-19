"""
Streamlit Application - London Bike Share Network Analysis
==========================================================

A comprehensive dashboard exploring the Santander Cycles (London) network through:
- Exploratory Data Analysis (EDA)
- Graph connectivity analysis
- Dimensionality reduction (SVD)
- Clustering (K-means & GMM)

Execute:
    streamlit run app.py
"""

import streamlit as st
from pathlib import Path

# Import page modules
from src.app_pages import home, eda, connectivity, svd, kmeans, gmm, conclusion

# Page configuration
st.set_page_config(
    page_title="Analyse du Réseau de Vélos à Londres",
    page_icon="🚲",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for better aesthetics
st.markdown(
    """
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .insight-box {
        background-color: #e3f2fd;
        border-left: 5px solid #1976d2;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
        color: #1565c0;
        font-size: 0.95rem;
        line-height: 1.6;
    }
    .insight-box strong {
        color: #0d47a1;
        font-weight: 700;
    }
    .warning-box {
        background-color: #fff3e0;
        border-left: 5px solid #f57c00;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
        color: #e65100;
        font-size: 0.95rem;
        line-height: 1.6;
    }
    .warning-box strong {
        color: #bf360c;
        font-weight: 700;
    }
    .success-box {
        background-color: #e8f5e9;
        border-left: 5px solid #388e3c;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
        color: #1b5e20;
        font-size: 0.95rem;
        line-height: 1.6;
    }
    .success-box strong {
        color: #1b5e20;
        font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar navigation
st.sidebar.title("🚲 Navigation")
st.sidebar.markdown("---")

# Page selection
pages = {
    "🏠 Accueil": home,
    "📊 Analyse Exploratoire": eda,
    "🕸️ Réseau & Connectivité": connectivity,
    "🔬 Réduction de Dimension (SVD)": svd,
    "🎯 Clustering K-means": kmeans,
    "📈 Mélange Gaussien (GMM)": gmm,
    "🎓 Conclusions & Insights": conclusion,
}

selected_page = st.sidebar.radio("Sélectionne un chapitre :", list(pages.keys()))

# Mode selector
st.sidebar.markdown("---")
st.sidebar.subheader("⚙️ Paramètres")
app_mode = st.sidebar.radio(
    "Mode de calcul :",
    ["Rapide (résultats en cache)", "Flexible (recalcul léger autorisé)"],
    help="Mode rapide : charge uniquement les résultats pré-calculés. Mode flexible : permet le recalcul optionnel.",
)
RECOMPUTE_MODE = app_mode == "Flexible (allow light recomputation)"

# Store in session state for pages to access
st.session_state["recompute_mode"] = RECOMPUTE_MODE

# Project info in sidebar
st.sidebar.markdown("---")
st.sidebar.markdown("### 📁 Informations Projet")
st.sidebar.markdown(
    """
**Données :** Santander Cycles (Londres)  
**Période :** 15 août - 19 sept 2017  
**Stations :** 778  
**Trajets :** ~1 047 000  
"""
)

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown(
    "<small>Construit avec Streamlit 🎈 | Projet Data Science 2024-2025</small>",
    unsafe_allow_html=True,
)

# Display selected page
pages[selected_page].show()
