from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn
from datetime import datetime

# Import our local modules
from .models_loader import predictor
from .utils import get_disease_alert, get_fertilizer_rec, calculate_area_acres
from .db_json import save_prediction, get_history

app = FastAPI(title="Arginode Offline Server")

# Enable CORS so our React frontend can talk to this Python backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Data Models (Input Validation) ---
class SensorData(BaseModel):
    N: float
    P: float
    K: float
    pH: float
    temperature: float
    humidity: float
    rainfall: float
    latitude: float
    longitude: float
    place_name: Optional[str] = "Unknown Field"

class AreaRequest(BaseModel):
    coordinates: List[List[float]] # Expecting [[lat, lon], [lat, lon], ...]

# --- API Routes ---

@app.get("/")
def health_check():
    """Simple check to see if server is running."""
    return {"status": "running", "mode": "offline"}

@app.post("/predict_crop")
def predict_crop(data: SensorData):
    """Main endpoint: Receives sensor data, runs AI, returns results."""
    try:
        # 1. Run AI Prediction
        crop, conf = predictor.predict(
            data.N, data.P, data.K, data.pH, 
            data.temperature, data.humidity, data.rainfall
        )
        
        # 2. Look up auxiliary info
        fertilizer = get_fertilizer_rec(crop)
        alerts = get_disease_alert(crop)
        
        # 3. Format result
        result = {
            "predicted_crop": crop,
            "confidence": round(float(conf), 2),
            "fertilizer": fertilizer,
            "disease_alerts": alerts,
            "latitude": data.latitude,
            "longitude": data.longitude,
            "place_name": data.place_name,
            "timestamp": datetime.now().isoformat()
        }
        
        # 4. Save to local history
        save_prediction(result)
        
        return result
        
    except Exception as e:
        # If something goes wrong, tell the frontend
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history")
def read_history():
    """Returns all saved predictions."""
    return get_history()

@app.post("/calculate_area")
def get_area(req: AreaRequest):
    """Calculates area from a list of coordinates."""
    # Convert [[lat,lon],...] to [(lat,lon),...] tuples
    coords_tuples = [(c[0], c[1]) for c in req.coordinates]
    acres = calculate_area_acres(coords_tuples)
    return {"area_acres": acres}

@app.get("/latest")
def get_latest_prediction():
    """Returns only the most recent prediction for the live dashboard."""
    history = get_history()
    if not history:
        return {} # Return empty if no data yet
    return history[-1]

if __name__ == "__main__":
    print("🚀 Starting Offline Server at http://0.0.0.0:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)