import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib
import json
import os

# Setup directories
os.makedirs("models", exist_ok=True)

DATA_PATH = os.path.join("data", "synthetic_crop_data.csv")
FERT_PATH = os.path.join("data", "arginode_corrected_fertilizers.csv")

def train():
    if not os.path.exists(DATA_PATH):
        print("❌ Data not found. Run generate_synthetic_crop_data.py first.")
        return

    print("🔄 Loading training data...")
    df = pd.read_csv(DATA_PATH)
    
    X = df[['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']]
    y = df['label']
    
    # Encoding labels (converting crop names to numbers for AI)
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    
    # Scaling features (normalizing NPK values so they are comparable)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Train/Test split
    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y_encoded, test_size=0.2, random_state=42)
    
    print("🚀 Training RandomForest Model (this may take a moment)...")
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    acc = accuracy_score(y_test, model.predict(X_test))
    print(f"✅ Model trained with accuracy: {acc:.2f}")
    
    # Save artifacts for offline use
    joblib.dump(model, os.path.join("models", "crop_model.joblib"))
    joblib.dump(le, os.path.join("models", "label_encoder.joblib"))
    joblib.dump(scaler, os.path.join("models", "scaler.joblib"))
    print("💾 AI models saved to models/ directory.")

    # --- Fertilizer Map Generation from YOUR CSV ---
    print("🔄 Generating fertilizer lookup map...")
    fert_map = {}
    
    if os.path.exists(FERT_PATH):
        try:
            fert_df = pd.read_csv(FERT_PATH)
            # Normalize column names to lowercase to be safe
            fert_df.columns = [c.lower().strip() for c in fert_df.columns]

            if 'crop' in fert_df.columns and 'fertilizer_recommendation' in fert_df.columns:
                for _, row in fert_df.iterrows():
                    crop_name = str(row['crop']).lower().strip()
                    fert_rec = str(row['fertilizer_recommendation']).strip()
                    # Only store if we haven't seen this crop yet (simple lookup)
                    if crop_name not in fert_map:
                         fert_map[crop_name] = fert_rec
                print(f"✅ Loaded {len(fert_map)} fertilizer recommendations from CSV.")
            else:
                 print(f"⚠️ CSV columns mismatch. Found: {fert_df.columns.tolist()}")
        except Exception as e:
            print(f"⚠️ Error reading fertilizer CSV: {e}")
    else:
        print("⚠️ Fertilizer CSV not found in data/ folder.")
    
    # Ensure every possible crop from our AI model has at least a default recommendation
    for crop in le.classes_:
        crop_lower = crop.lower()
        if crop_lower not in fert_map:
            fert_map[crop_lower] = "Standard NPK (Generic Recommendation)"

    with open(os.path.join("models", "fertilizer_map.json"), "w") as f:
        json.dump(fert_map, f, indent=2)
    print("💾 Fertilizer map saved to models/fertilizer_map.json")

if __name__ == "__main__":
    train()