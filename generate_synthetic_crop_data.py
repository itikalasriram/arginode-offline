import pandas as pd
import numpy as np
import os

# Ensure data directory exists
os.makedirs("data", exist_ok=True)

def generate_data(n_samples=2000):
    """Generates synthetic agricultural data for offline training."""
    print(f"⚙️ Generating {n_samples} synthetic records...")
    np.random.seed(42)
    
    crops = ['rice', 'maize', 'chickpea', 'kidneybeans', 'pigeonpeas', 
             'mothbeans', 'mungbean', 'blackgram', 'lentil', 'pomegranate', 
             'banana', 'mango', 'grapes', 'watermelon', 'muskmelon', 'apple', 
             'orange', 'papaya', 'coconut', 'cotton', 'jute', 'coffee']
    
    data = {
        'N': np.random.randint(0, 140, n_samples),
        'P': np.random.randint(5, 145, n_samples),
        'K': np.random.randint(5, 205, n_samples),
        'temperature': np.random.uniform(8.8, 43.7, n_samples),
        'humidity': np.random.uniform(14.2, 99.9, n_samples),
        'ph': np.random.uniform(3.5, 9.9, n_samples),
        'rainfall': np.random.uniform(20.2, 298.5, n_samples),
        'label': np.random.choice(crops, n_samples)
    }
    
    df = pd.DataFrame(data)
    output_path = os.path.join("data", "synthetic_crop_data.csv")
    df.to_csv(output_path, index=False)
    print(f"✅ Synthetic data generated at: {output_path}")

if __name__ == "__main__":
    generate_data()