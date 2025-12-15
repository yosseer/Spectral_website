from flask import Flask, render_template, request, jsonify
import numpy as np
import pandas as pd
from sklearn.datasets import make_circles
from sklearn.preprocessing import MinMaxScaler
from sklearn.cluster import KMeans
from sklearn.neighbors import kneighbors_graph
from scipy.sparse.linalg import eigsh
from scipy.spatial.distance import pdist, squareform
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import io
import base64
import time
import traceback

app = Flask(__name__)

def manual_spectral_clustering(X, n_clusters=2, affinity='nearest_neighbors', n_neighbors=15, 
                               gamma=1.0, epsilon=0.5, laplacian='unnormalized', random_state=42):
    """
    Manual implementation of Spectral Clustering with all variants
    """
    # Step 1: Affinity matrix A
    if affinity == 'epsilon':
        pairwise_dists = squareform(pdist(X, 'euclidean'))
        A = (pairwise_dists < epsilon).astype(float)
        np.fill_diagonal(A, 0)
        
    elif affinity == 'nearest_neighbors':
        A = kneighbors_graph(X, n_neighbors=n_neighbors, mode='connectivity', include_self=False)
        A = A.toarray()
        A = (A + A.T) / 2
        
    elif affinity == 'rbf':
        pairwise_dists = squareform(pdist(X, 'euclidean'))
        A = np.exp(-gamma * pairwise_dists ** 2)
    else:
        raise ValueError("Affinity must be 'epsilon', 'nearest_neighbors' or 'rbf'")
    
    # Step 2: Degree matrix D
    D = np.diag(np.sum(A, axis=1))
    
    # Step 3: Compute Laplacian matrix
    if laplacian == 'unnormalized':
        L = D - A
    elif laplacian == 'symmetric':
        D_inv_sqrt = np.diag(1.0 / np.sqrt(np.diag(D) + 1e-10))
        L = np.eye(A.shape[0]) - D_inv_sqrt @ A @ D_inv_sqrt
    elif laplacian == 'random_walk':
        D_inv = np.diag(1.0 / (np.diag(D) + 1e-10))
        L = np.eye(A.shape[0]) - D_inv @ A
    else:
        raise ValueError("Laplacian must be 'unnormalized', 'symmetric', or 'random_walk'")
    
    # Step 4: Compute eigenvectors
    eigenvalues, eigenvectors = eigsh(L, k=n_clusters+1, which='SM')
    eigenvectors = eigenvectors[:, 1:n_clusters+1]
    
    # Step 5: Normalize rows of eigenvectors
    eigenvectors = eigenvectors / (np.linalg.norm(eigenvectors, axis=1, keepdims=True) + 1e-10)
    
    # Step 6: Cluster using K-Means
    kmeans = KMeans(n_clusters=n_clusters, init='k-means++', n_init=20, random_state=random_state)
    labels = kmeans.fit_predict(eigenvectors)
    
    return labels, eigenvalues, eigenvectors

def generate_sine_dataset(n_samples=1000, noise_level=0.75):
    """Generate sine wave dataset"""
    X = np.zeros(shape=(n_samples, 2))
    
    for i in range(n_samples):
        X[i, 0] = float(i)
        if i % 2 == 0:
            X[i, 1] = 1.0 + (np.random.uniform(0.65, noise_level)) * np.sin(float(i) / 100.0)
        else:
            X[i, 1] = 0.1 + (np.random.uniform(0.5, noise_level * 0.85)) * np.sin(float(i) / 100.0)
    
    return X

def generate_circle_dataset(n_samples_inner=1000, n_samples_outer=2000, noise=0.07, factor=0.1):
    """Generate circle dataset"""
    X_small, y_small = make_circles(n_samples=(n_samples_inner, n_samples_outer), 
                                     random_state=3, noise=noise, factor=factor)
    X_large, y_large = make_circles(n_samples=(n_samples_inner, n_samples_outer), 
                                     random_state=3, noise=noise, factor=0.6)
    y_large[y_large==1] = 2
    X_circles = np.vstack([X_small, X_large])
    
    return X_circles

def plot_to_base64(fig):
    """Convert matplotlib figure to base64 string"""
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight', dpi=100)
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    return img_base64

@app.route('/')
def index():
    """Main menu page"""
    return render_template('index.html')

@app.route('/dataset/<dataset_type>')
def dataset_page(dataset_type):
    """Dataset selection and configuration page"""
    return render_template('dataset.html', dataset_type=dataset_type)

@app.route('/generate_dataset', methods=['POST'])
def generate_dataset():
    """Generate and return raw dataset plot"""
    try:
        data = request.json
        dataset_type = data.get('dataset_type')
        
        if dataset_type == 'sine':
            n_samples = int(data.get('n_samples', 1000))
            noise_level = float(data.get('noise_level', 0.75))
            X = generate_sine_dataset(n_samples, noise_level)
            n_clusters = 2
            
        elif dataset_type == 'circle':
            n_samples_inner = int(data.get('n_samples_inner', 1000))
            n_samples_outer = int(data.get('n_samples_outer', 2000))
            noise = float(data.get('noise', 0.07))
            factor = float(data.get('factor', 0.1))
            X = generate_circle_dataset(n_samples_inner, n_samples_outer, noise, factor)
            n_clusters = 3
        else:
            return jsonify({'error': 'Invalid dataset type'}), 400
        
        # Create plot
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.scatter(X[:, 0], X[:, 1], color='red', s=20, alpha=0.6)
        ax.set_xlabel('X₁')
        ax.set_ylabel('X₂')
        ax.set_title(f'Raw {dataset_type.capitalize()} Dataset')
        ax.grid(True, alpha=0.3)
        
        img_base64 = plot_to_base64(fig)
        
        return jsonify({
            'plot': img_base64,
            'n_points': len(X),
            'n_clusters': n_clusters
        })
        
    except Exception as e:
        return jsonify({'error': str(e), 'traceback': traceback.format_exc()}), 500

@app.route('/run_clustering', methods=['POST'])
def run_clustering():
    """Run clustering and return results"""
    try:
        data = request.json
        dataset_type = data.get('dataset_type')
        
        # Generate dataset
        if dataset_type == 'sine':
            n_samples = int(data.get('n_samples', 1000))
            noise_level = float(data.get('noise_level', 0.75))
            X = generate_sine_dataset(n_samples, noise_level)
            n_clusters = 2
        else:
            n_samples_inner = int(data.get('n_samples_inner', 1000))
            n_samples_outer = int(data.get('n_samples_outer', 2000))
            noise = float(data.get('noise', 0.07))
            factor = float(data.get('factor', 0.1))
            X = generate_circle_dataset(n_samples_inner, n_samples_outer, noise, factor)
            n_clusters = 3
        
        # Normalize data
        scaler = MinMaxScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Get clustering parameters
        affinity = data.get('affinity', 'nearest_neighbors')
        n_neighbors = int(data.get('n_neighbors', 15))
        
        # Use gamma=1000 for circle dataset with RBF (matching reference code)
        if dataset_type == 'circle' and affinity == 'rbf':
            gamma = float(data.get('gamma', 1000.0))
        else:
            gamma = float(data.get('gamma', 1.0))
            
        epsilon = float(data.get('epsilon', 0.5))
        laplacian = data.get('laplacian', 'unnormalized')
        
        # Run K-Means
        start_kmeans = time.time()
        kmeans = KMeans(n_clusters=n_clusters, init='k-means++', n_init=20, random_state=42)
        kmeans_labels = kmeans.fit_predict(X_scaled)
        kmeans_time = time.time() - start_kmeans
        
        # Run Spectral Clustering with selected Laplacian type
        start_spectral = time.time()
        spectral_labels, eigenvalues, eigenvectors = manual_spectral_clustering(
            X_scaled, n_clusters=n_clusters, affinity=affinity,
            n_neighbors=n_neighbors, gamma=gamma, epsilon=epsilon,
            laplacian=laplacian, random_state=42
        )
        spectral_time = time.time() - start_spectral
        
        # Create comparison plot
        colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
        fig, axes = plt.subplots(1, 3, figsize=(18, 5))
        
        # Raw data
        axes[0].scatter(X[:, 0], X[:, 1], color='red', s=20, alpha=0.6)
        axes[0].set_title('Raw Dataset', fontsize=14, fontweight='bold')
        axes[0].set_xlabel('X₁')
        axes[0].set_ylabel('X₂')
        axes[0].grid(True, alpha=0.3)
        
        # K-Means
        for i in range(n_clusters):
            mask = kmeans_labels == i
            axes[1].scatter(X[mask, 0], X[mask, 1], color=colors[i], 
                          s=20, alpha=0.6, label=f'Cluster {i}')
        axes[1].set_title(f'K-Means\nTime: {kmeans_time:.4f}s', 
                         fontsize=14, fontweight='bold')
        axes[1].set_xlabel('X₁')
        axes[1].set_ylabel('X₂')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)
        
        # Spectral
        for i in range(n_clusters):
            mask = spectral_labels == i
            axes[2].scatter(X[mask, 0], X[mask, 1], color=colors[i], 
                          s=20, alpha=0.6, label=f'Cluster {i}')
        axes[2].set_title(f'Spectral Clustering\nTime: {spectral_time:.4f}s', 
                         fontsize=14, fontweight='bold')
        axes[2].set_xlabel('X₁')
        axes[2].set_ylabel('X₂')
        axes[2].legend()
        axes[2].grid(True, alpha=0.3)
        
        plt.tight_layout()
        comparison_plot = plot_to_base64(fig)
        
        return jsonify({
            'comparison_plot': comparison_plot,
            'kmeans_time': float(kmeans_time),
            'spectral_time': float(spectral_time)
        })
        
    except Exception as e:
        return jsonify({'error': str(e), 'traceback': traceback.format_exc()}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
