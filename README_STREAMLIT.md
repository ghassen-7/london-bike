# London Bike Share Network Analysis - Streamlit Dashboard

## 🚲 Overview

This Streamlit dashboard provides a **comprehensive, interactive exploration** of the London Santander Cycles network analysis. It covers the complete data science pipeline from exploratory analysis to clustering, with detailed pedagogical explanations for each step.

## 📁 Project Structure

```
projet/
├── app.py                          # Main Streamlit entry point
├── requirements.txt                # Python dependencies
├── src/
│   ├── app_pages/                  # Modular page components
│   │   ├── __init__.py
│   │   ├── home.py                 # Landing page
│   │   ├── eda.py                  # Exploratory Data Analysis
│   │   ├── connectivity.py         # Network/graph analysis
│   │   ├── svd.py                  # Dimensionality reduction
│   │   ├── kmeans.py               # K-means clustering
│   │   ├── gmm.py                  # Gaussian Mixture Model
│   │   └── conclusion.py           # Conclusions & insights
│   └── app_utils/                  # Utility modules
│       ├── __init__.py
│       ├── io.py                   # File loading (figures, CSVs, npy, npz)
│       ├── explain.py              # Centralized educational content
│       ├── metrics.py              # Light computations (stats, silhouette, etc.)
│       └── cache.py                # Streamlit caching wrappers
├── figs/                           # Pre-generated figures (PNG)
├── outputs/                        # Analysis outputs (npz, npy, csv)
├── reports/                        # Reports and tables
│   └── tables/                     # CSV tables
└── scripts/                        # Analysis pipeline scripts (01-06)
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

**Core requirements:**
- `streamlit>=1.28.0`
- `pandas>=2.0.0`
- `numpy>=1.24.0`
- `scipy>=1.10.0`
- `scikit-learn>=1.3.0`

### 2. Generate Analysis Outputs (if not already done)

Run the analysis pipeline scripts to generate figures and outputs:

```bash
python scripts/01_eda_q1.py
python scripts/02_connectivity_analysis.py
python scripts/02b_build_stations_enriched.py
python scripts/03_graph_visualization.py
python scripts/04_dimensionality_reduction.py
python scripts/05_clustering_kmeans.py
python scripts/06_gmm_clustering.py
```

### 3. Launch the Dashboard

```bash
streamlit run app.py
```

The app will open in your default browser at `http://localhost:8501`.

## 📊 Dashboard Features

### Navigation
- **Sidebar menu**: Navigate through 7 chapters (Home → EDA → Connectivity → SVD → K-means → GMM → Conclusions)
- **App mode**: Toggle between "Fast" (cached results only) and "Flexible" (allow light recomputation)

### Pages

1. **🏠 Home**
   - Project overview and key metrics
   - Pipeline visualization
   - Data availability check
   - Quick insights preview

2. **📊 Exploratory Data Analysis**
   - Journey duration distribution
   - Temporal patterns (hour, day, heatmap)
   - Station popularity (top starts/ends)
   - Detailed explanations for each visualization

3. **🕸️ Network & Connectivity**
   - Matrix A statistics (sparsity, degree distribution)
   - Edge weight and degree histograms
   - Geographic network visualization
   - Hub-and-spoke structure analysis

4. **🔬 Dimensionality Reduction (SVD)**
   - Explained variance curve
   - Component selection rationale (n=20)
   - TruncatedSVD vs PCA comparison
   - Latent space interpretation

5. **🎯 K-means Clustering**
   - Elbow and silhouette analysis
   - Optimal K selection (k=2)
   - Cluster spatial distribution map
   - Cluster profiles and quality metrics

6. **📈 Gaussian Mixture Model**
   - BIC/AIC model selection
   - Uncertainty/confidence map
   - Probability distribution analysis
   - GMM vs K-means comparison

7. **🎓 Conclusions & Insights**
   - 8 key takeaways (expandable)
   - Executive summary
   - Limitations and future perspectives
   - Exportable text summary

## 🎨 Design Philosophy

- **Educational**: Every figure comes with 3-part explanation (What/Why/Implication)
- **Professional**: Clean layout with metrics, callouts, and color-coded insights
- **Interactive**: Expanders, tabs, and dynamic content
- **Comprehensive**: Full pipeline coverage with no steps skipped
- **Fast**: Uses pre-computed results by default (no heavy recomputation)

## 📦 Required Input Files

The app expects the following files to be present:

### Figures (`figs/`)
- `01_duration_distribution.png`
- `02_trips_by_hour.png`, `03_trips_by_dayofweek.png`, `04_heatmap_day_hour.png`
- `05_top_start_stations.png`, `06_top_end_stations.png`
- `20_A_weight_distribution.png`, `21_A_degree_distribution.png`
- `30_graph_geo_top_edges.png`
- `40_svd_explained_variance.png`
- `50_kmeans_elbow.png`, `51_kmeans_silhouette.png`, `52_kmeans_clusters_map.png`
- `60_gmm_bic_aic.png`, `61_gmm_clusters_uncertainty_map.png`

### Data (`outputs/`)
- `A_data.npz` (connectivity matrix)
- `station_index_mapping.csv`
- `stations_enriched.csv`
- `Z_svd.npy` (SVD embeddings)
- `Z_svd_metadata.json`
- `kmeans_labels.csv`
- `gmm_labels.csv`
- `gmm_responsibilities.npy`

### Reports (`reports/` and `reports/tables/`)
- `04_svd_variance.csv`
- `05_kmeans_metrics.csv`
- `06_gmm_metrics.csv`
- `tables/station_usage.csv`

**Missing files?** The app will display helpful error messages indicating which script to run.

## 🛠️ Customization

### Adding New Explanations
Edit `src/app_utils/explain.py` to add/modify educational content:

```python
EDA_EXPLANATIONS = {
    "your_key": {
        "what": "What we see...",
        "why": "Why it's like this...",
        "implication": "What it implies...",
    }
}
```

### Adding New Metrics
Edit `src/app_utils/metrics.py` to add computation functions:

```python
def your_metric(data):
    # Compute something
    return result
```

### Styling
Custom CSS is embedded in `app.py`. Modify the `<style>` block for custom colors/fonts.

## 🐛 Troubleshooting

**Issue**: "Missing [X] files" error
- **Solution**: Run the corresponding pipeline script (e.g., `python scripts/01_eda_q1.py`)

**Issue**: `ModuleNotFoundError: No module named 'streamlit'`
- **Solution**: `pip install -r requirements.txt`

**Issue**: Dashboard is slow
- **Solution**: Ensure "Fast" mode is selected in sidebar (uses cached results only)

**Issue**: Figures not displaying
- **Solution**: Check that `figs/` directory contains all PNG files

## 📝 Development

To extend the dashboard:

1. **Add a new page**: Create `src/app_pages/your_page.py` with a `show()` function
2. **Register in app**: Import and add to `pages` dict in `app.py`
3. **Add explanations**: Update `src/app_utils/explain.py`
4. **Add utilities**: Update `src/app_utils/io.py` or `metrics.py` as needed

## 📄 License & Credits

- **Dataset**: Transport for London (TfL) Santander Cycles
- **Period**: August 15 - September 19, 2017
- **Analysis**: Data Science Project 2024-2025
- **Built with**: Streamlit, Python, Scikit-learn, NetworkX

## 🎓 Educational Use

This dashboard is designed as a **teaching tool** for data science concepts:
- Graph theory and network analysis
- Dimensionality reduction (SVD)
- Clustering algorithms (K-means, GMM)
- Model selection and validation
- Data visualization and storytelling

Feel free to adapt for your own projects!

---

**Questions or feedback?** Explore the code and enjoy the analysis! 🚲📊
