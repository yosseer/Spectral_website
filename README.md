# Spectral Clustering Interactive Tutorial Website

An interactive web-based tutorial for learning Spectral Clustering, created by Yosser Fhal.

## Features

### 🎯 Interactive Learning
- **Dataset Selection**: Choose between Sine Wave or Concentric Circles datasets
- **Parameter Control**: Adjust dataset parameters in real-time
  - Sample size
  - Noise levels
  - Dataset-specific parameters

### ⚙️ Clustering Configuration
- **Graph Construction Methods**:
  - k-Nearest Neighbors (k-NN)
  - Fully-Connected (RBF/Gaussian)
  - ε-Neighborhood

- **Laplacian Types**:
  - Unnormalized (L = D - A)
  - Symmetric Normalized (Shi & Malik 2000)
  - Random Walk Normalized (Ng, Jordan & Weiss 2002)

### 📊 Comprehensive Results
- Side-by-side comparison: Raw Data vs K-Means vs Spectral Clustering
- Performance metrics:
  - Silhouette Score
  - Computation Time
- Eigenvalue analysis
- Spectral embedding visualization

### 🎓 Educational Content
- Explanations of all concepts
- Visual demonstrations
- Parameter effects explained
- Best practices guidance

## Installation

1. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

2. **Run the application**:
```bash
python app.py
```

3. **Open your browser** and navigate to:
```
http://localhost:5000
```

## Project Structure

```
spectral_website/
├── app.py                          # Flask application
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── static/
│   ├── css/
│   │   └── style.css              # Stylesheet
│   └── js/
│       └── main.js                # JavaScript functionality
└── templates/
    ├── index.html                  # Main menu page
    └── dataset.html                # Dataset configuration and results page
```

## Usage Guide

### 1. Select a Dataset
- **Sine Wave**: Two interleaved sine waves (non-convex, 2 clusters)
- **Concentric Circles**: Nested circular patterns (non-convex, 3 clusters)

### 2. Configure Dataset Parameters
- Adjust sample size, noise level, and other dataset-specific parameters
- Click "Generate Dataset" to visualize the raw data

### 3. Configure Clustering
- Choose graph construction method (k-NN, RBF, or ε-neighborhood)
- Select Laplacian type (unnormalized, symmetric, or random walk)
- Adjust method-specific parameters

### 4. Run Clustering
- Click "Run Spectral Clustering"
- View comparison plots, metrics, and eigenanalysis

## Key Concepts Explained

### Spectral Clustering
Uses graph theory and linear algebra to cluster non-convex data by:
1. Building a similarity graph
2. Computing the graph Laplacian
3. Finding eigenvectors that reveal cluster structure
4. Applying K-Means in the spectral embedding space

### Why It Works Better Than K-Means
- K-Means assumes spherical clusters based on Euclidean distance
- Spectral Clustering uses graph connectivity to handle arbitrary shapes
- Ideal for non-convex, complex patterns

### Graph Construction Methods
- **k-NN**: Local structure, sparse graph
- **RBF**: Global relationships, dense graph
- **ε-neighborhood**: Distance threshold-based

### Laplacian Normalization
- **Unnormalized**: Simple but sensitive to node degree
- **Symmetric**: Balances node importance symmetrically
- **Random Walk**: Interpretable as random walk probabilities

## Technologies Used

- **Backend**: Python, Flask
- **Data Science**: NumPy, Pandas, Scikit-learn, SciPy
- **Visualization**: Matplotlib
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)

## Performance Notes

- Larger datasets (>2000 points) may take longer to process
- RBF affinity creates dense matrices (slower for large datasets)
- Symmetric and Random Walk Laplacians require additional computations

## Author

**Yosser Fhal**

Created as an educational tool for understanding Spectral Clustering on non-convex datasets.

## License

This project is for educational purposes.
"# Spectral_website" 
