from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pickle
import os
import math
import sqlite3
import pandas as pd

# 1. FastAPI App Initialization (Yahan se 'app' define hota hai!)
app = FastAPI(title="Upchar Setu API Engine", version="1.5")

# 2. CORS Middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Path Management & Resource Loading
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(BASE_DIR, "hospital_load_model.pkl")
db_path = os.path.join(BASE_DIR, "upchar_setu.db")

if not os.path.exists(model_path):
    raise RuntimeError(f"❌ Model missing at {model_path}")

with open(model_path, "rb") as file:
    model = pickle.load(file)

# 4. Helper Functions
def get_db_connection():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

class EmergencyRequest(BaseModel):
    hospital_id: int
    month: int
    is_monsoon: int
    is_heatwave: int
    patient_x: float  
    patient_y: float  

def calculate_distance(x1, y1, x2, y2):
    return math.sqrt((x2 - x1)**2 + (y2 - y1)**2) * 111.0  

@app.get("/")
def health_check():
    return {"status": "Online", "service": "Upchar Setu Core Engine"}

# 5. The Main Endpoint (Sahi integration aur clean parameters ke saath)
@app.post("/predict-and-route")
async def predict_and_route(request: EmergencyRequest):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM hospitals WHERE hospital_id = ?", (request.hospital_id,))
    target_row = cursor.fetchone()
    
    if not target_row:
        conn.close()
        raise HTTPException(status_code=404, detail="Facility not found")
    
    target_hospital = dict(target_row)
    
    feature_names = ["hospital_id", "month", "is_monsoon", "is_heatwave"]
    features_df = pd.DataFrame(
        [[request.hospital_id, request.month, request.is_monsoon, request.is_heatwave]], 
        columns=feature_names
    )
    
    predicted_load = float(model.predict(features_df)[0])
    
    # Safe space mapping for official query string parsing
    hospital_query = target_hospital['name'].replace(" ", "+")
    
    # Standard official Google Maps layout using universal redirect standard parameters
    direct_maps_url = f"https://www.google.com/maps/dir/?api=1&origin={request.patient_x},{request.patient_y}&destination={target_hospital['x']},{target_hospital['y']}&query={hospital_query}&travelmode=driving"
    
    response_data = {
        "requested_hospital": target_hospital["name"],
        "predicted_occupancy_load": f"{predicted_load:.2f}%",
        "action": "PROCEED",
        "message": "Capacity verified. Proceed safely.",
        "google_maps_url": direct_maps_url,
        "alternatives": []
    }
    
    if predicted_load >= 85.0:
        cursor.execute("SELECT * FROM hospitals WHERE hospital_id != ?", (request.hospital_id,))
        all_alternatives = cursor.fetchall()
        valid_alternatives = []
        
        for row in all_alternatives:
            h_info = dict(row)
            alt_df = pd.DataFrame(
                [[h_info["hospital_id"], request.month, request.is_monsoon, request.is_heatwave]], 
                columns=feature_names
            )
            alt_load = float(model.predict(alt_df)[0])
            
            if alt_load < 85.0:
                dist = calculate_distance(request.patient_x, request.patient_y, h_info["x"], h_info["y"])
                
                alt_hospital_query = h_info['name'].replace(" ", "+")
                
                # Identical production standard structure for alternative setups
                maps_link = f"https://www.google.com/maps/dir/?api=1&origin={request.patient_x},{request.patient_y}&destination={h_info['x']},{h_info['y']}&query={alt_hospital_query}&travelmode=driving"
                
                valid_alternatives.append({
                    "hospital_id": h_info["hospital_id"],
                    "name": h_info["name"],
                    "distance_km": round(dist, 2),
                    "predicted_load": round(alt_load, 2),
                    "google_maps_url": maps_link
                })
        
        valid_alternatives = sorted(valid_alternatives, key=lambda k: k['distance_km'])
        
        if valid_alternatives:
            response_data["action"] = "DIVERT_TRIGGERED"
            response_data["alternatives"] = valid_alternatives
        else:
            response_data["action"] = "SYSTEM_OVERLOAD"

    conn.close()
    return response_data