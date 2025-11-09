import json
import os
from datetime import datetime

# Define where to save the history file
DB_DIR = "db"
DB_FILE = os.path.join(DB_DIR, "predictions.json")

def init_db():
    """Creates the db directory and empty JSON file if they don't exist."""
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, 'w') as f:
            json.dump([], f)

def save_prediction(data):
    """Saves a new prediction record to the JSON file."""
    init_db()
    try:
        with open(DB_FILE, 'r') as f:
            history = json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        history = []
        
    # Add a timestamp if one isn't provided
    if "timestamp" not in data:
        data["timestamp"] = datetime.now().isoformat()
        
    history.append(data)
    
    with open(DB_FILE, 'w') as f:
        json.dump(history, f, indent=2)

def get_history():
    """Reads all past predictions."""
    init_db()
    try:
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    except:
        return []