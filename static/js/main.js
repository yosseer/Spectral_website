// Update slider values display
document.querySelectorAll('input[type="range"]').forEach(slider => {
    const valueDisplay = document.getElementById(slider.id + '_value');
    if (valueDisplay) {
        slider.addEventListener('input', () => {
            valueDisplay.textContent = slider.value;
        });
    }
});

// Toggle accordion
function toggleAccordion(header) {
    const content = header.nextElementSibling;
    const isActive = header.classList.contains('active');
    
    // Close all accordions
    document.querySelectorAll('.accordion-header').forEach(h => {
        h.classList.remove('active');
        h.nextElementSibling.classList.remove('active');
    });
    
    // Open clicked accordion if it wasn't active
    if (!isActive) {
        header.classList.add('active');
        content.classList.add('active');
    }
}

// Open first accordion by default
window.addEventListener('DOMContentLoaded', () => {
    const firstAccordion = document.querySelector('.accordion-header');
    if (firstAccordion) {
        firstAccordion.click();
    }
});

// Handle affinity method change
document.querySelectorAll('input[name="affinity"]').forEach(radio => {
    radio.addEventListener('change', (e) => {
        // Hide all param sections
        document.querySelectorAll('.param-section').forEach(section => {
            section.style.display = 'none';
        });
        
        // Show relevant param section
        const value = e.target.value;
        if (value === 'nearest_neighbors') {
            document.getElementById('knn-params').style.display = 'block';
        } else if (value === 'rbf') {
            document.getElementById('rbf-params').style.display = 'block';
        } else if (value === 'epsilon') {
            document.getElementById('epsilon-params').style.display = 'block';
        }
    });
});

// Generate Dataset
function generateDataset() {
    const loading = document.getElementById('loading');
    loading.style.display = 'flex';
    
    // Collect parameters
    const params = {
        dataset_type: datasetType
    };
    
    if (datasetType === 'sine') {
        params.n_samples = parseInt(document.getElementById('n_samples').value);
        params.noise_level = parseFloat(document.getElementById('noise_level').value);
    } else {
        params.n_samples_inner = parseInt(document.getElementById('n_samples_inner').value);
        params.n_samples_outer = parseInt(document.getElementById('n_samples_outer').value);
        params.noise = parseFloat(document.getElementById('noise').value);
        params.factor = parseFloat(document.getElementById('factor').value);
    }
    
    // Make API call
    fetch('/generate_dataset', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(params)
    })
    .then(response => response.json())
    .then(data => {
        loading.style.display = 'none';
        
        if (data.error) {
            alert('Error: ' + data.error);
            console.error(data.traceback);
            return;
        }
        
        // Display raw dataset
        document.getElementById('raw-dataset-plot').src = 'data:image/png;base64,' + data.plot;
        document.getElementById('n_points').textContent = data.n_points;
        document.getElementById('n_clusters').textContent = data.n_clusters;
        
        // Show sections
        document.getElementById('raw-dataset-section').style.display = 'block';
        document.getElementById('clustering-config-section').style.display = 'block';
        
        // Scroll to raw dataset
        document.getElementById('raw-dataset-section').scrollIntoView({ behavior: 'smooth' });
    })
    .catch(error => {
        loading.style.display = 'none';
        alert('Error: ' + error.message);
        console.error(error);
    });
}

// Run Clustering
function runClustering() {
    const loading = document.getElementById('loading');
    loading.style.display = 'flex';
    
    // Collect all parameters
    const params = {
        dataset_type: datasetType
    };
    
    // Dataset parameters
    if (datasetType === 'sine') {
        params.n_samples = parseInt(document.getElementById('n_samples').value);
        params.noise_level = parseFloat(document.getElementById('noise_level').value);
    } else {
        params.n_samples_inner = parseInt(document.getElementById('n_samples_inner').value);
        params.n_samples_outer = parseInt(document.getElementById('n_samples_outer').value);
        params.noise = parseFloat(document.getElementById('noise').value);
        params.factor = parseFloat(document.getElementById('factor').value);
    }
    
    // Clustering parameters
    params.affinity = document.querySelector('input[name="affinity"]:checked').value;
    
    if (params.affinity === 'nearest_neighbors') {
        params.n_neighbors = parseInt(document.getElementById('n_neighbors').value);
    } else if (params.affinity === 'rbf') {
        params.gamma = parseFloat(document.getElementById('gamma').value);
    } else if (params.affinity === 'epsilon') {
        params.epsilon = parseFloat(document.getElementById('epsilon').value);
    }
    
    // Make API call
    fetch('/run_clustering', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(params)
    })
    .then(response => response.json())
    .then(data => {
        loading.style.display = 'none';
        
        if (data.error) {
            alert('Error: ' + data.error);
            console.error(data.traceback);
            return;
        }
        
        // Display results
        document.getElementById('comparison-plot').src = 'data:image/png;base64,' + data.comparison_plot;
        
        // Update metrics
        document.getElementById('kmeans-time').textContent = data.kmeans_time.toFixed(4) + 's';
        document.getElementById('spectral-time').textContent = data.spectral_time.toFixed(4) + 's';
        
        // Show results section
        document.getElementById('results-section').style.display = 'block';
        
        // Scroll to results
        document.getElementById('results-section').scrollIntoView({ behavior: 'smooth' });
    })
    .catch(error => {
        loading.style.display = 'none';
        alert('Error: ' + error.message);
        console.error(error);
    });
}
