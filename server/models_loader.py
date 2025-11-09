import joblib
import os
import numpy as np

MODEL_DIR = "models"

class CropPredictor:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.le = None
        self.load_models()

    def load_models(self):
        print("⏳ Loading AI models into memory...")
        try:
            self.model = joblib.load(os.path.join(MODEL_DIR, "crop_model.joblib"))
            self.scaler = joblib.load(os.path.join(MODEL_DIR, "scaler.joblib"))
            self.le = joblib.load(os.path.join(MODEL_DIR, "label_encoder.joblib"))
            print("✅ Models loaded successfully!")
        except FileNotFoundError:
            print("❌ CRITICAL ERROR: Models not found.")
            print("👉 Please complete Step 1 and run 'python train_crop_model.py' first.")

    def predict(self, N, P, K, ph, temp, hum, rain):
        if not self.model:
            raise Exception("AI Model is not loaded.")
            
        # Prepare data exactly how the model was trained
        features = np.array([[N, P, K, temp, hum, ph, rain]])
        features_scaled = self.scaler.transform(features)
        
        # Get prediction and confidence score
        prediction_idx = self.model.predict(features_scaled)[0]
        probs = self.model.predict_proba(features_scaled)
        confidence = np.max(probs)
        
        # Convert numerical prediction back to crop name
        predicted_crop = self.le.inverse_transform([prediction_idx])[0]
        
        return predicted_crop, confidence

# Create a single instance to be used by the main server
predictor = CropPredictor()