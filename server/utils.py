from pyproj import Geod
import json
import os

# --- Rule-based Disease Alerts ---
DISEASE_ALERTS = {
  "banana": ["Panama Disease", "Sigatoka Leaf Spot"],
  "coconut": ["Bud Rot", "Leaf Blight"],
  "coffee": ["Coffee Leaf Rust", "Berry Disease"],
  "cotton": ["Bollworm", "Leaf Curl Virus"],
  "jute": ["Stem Rot", "Anthracnose"],
  "maize": ["Stalk Rot", "Maize Rust"],
  "mulberry": ["Powdery Mildew", "Leaf Spot"],
  "potato": ["Late Blight", "Common Scab"],
  "pulses": ["Powdery Mildew", "Rust", "Aphids"],
  "rice": ["Brown Spot", "Sheath Blight", "Rice Blast"],
  "sugarcane": ["Red Rot", "Sugarcane Smut"],
  "tea": ["Blister Blight", "Red Spider Mite"],
  "wheat": ["Wheat Rust", "Powdery Mildew"],
  "default": ["No specific alerts available right now."]
}

FERT_MAP_PATH = os.path.join("models", "fertilizer_map.json")
_fert_cache = None

def get_disease_alert(crop_name):
    """Returns disease alerts based on crop name."""
    return DISEASE_ALERTS.get(crop_name.lower(), DISEASE_ALERTS["default"])

def get_fertilizer_rec(crop_name):
    """Looks up fertilizer recommendation from the map generated in Step 1."""
    global _fert_cache
    if _fert_cache is None:
        # Load the map once and cache it in memory
        if os.path.exists(FERT_MAP_PATH):
            with open(FERT_MAP_PATH, 'r') as f:
                _fert_cache = json.load(f)
        else:
            _fert_cache = {}
    
    return _fert_cache.get(crop_name.lower(), "Standard NPK recommended")

def calculate_area_acres(coords_list):
    """
    Calculates area in acres from a list of GPS coordinates [(lat, lon), ...].
    Uses geodesic calculation for accuracy without internet.
    """
    if len(coords_list) < 3:
        return 0.0
        
    geod = Geod(ellps="WGS84")
    # Note: geod expects (lon, lat), not (lat, lon)
    lons = [c[1] for c in coords_list]
    lats = [c[0] for c in coords_list]
    
    poly_area, poly_perimeter = geod.polygon_area_perimeter(lons, lats)
    area_sq_meters = abs(poly_area)
    # Convert square meters to acres
    area_acres = area_sq_meters * 0.000247105
    return round(area_acres, 4)