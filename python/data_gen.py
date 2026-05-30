import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
output_path = os.path.join(BASE_DIR, "historical_hospital_data.csv")

# Simulated hospital configurations with baseline capacities
hospitals = [
    {"id": 1, "name": "AIIMS Delhi", "base_load": 70},        
    {"id": 2, "name": "Safdarjung Hospital", "base_load": 65}, 
    {"id": 3, "name": "Noida Community Health Center", "base_load": 30} 
]

start_date = datetime(2024, 1, 1)
end_date = datetime(2025, 12, 31) 
delta = end_date - start_date

data_rows = []

print("⏳ Simulating historical data engine with environmental stressors...")

# Daily logs simulation loop
for i in range(delta.days + 1):
    current_date = start_date + timedelta(days=i)
    month = current_date.month
    
    # Environmental metrics mapping
    is_monsoon = 1 if month in [7, 8, 9] else 0
    is_heatwave = 1 if month in [5, 6] else 0

    for hosp in hospitals:
        # Base daily fluctuations
        daily_load = hosp["base_load"] + np.random.randint(-10, 10)
        
        # Apply environmental spike vectors
        if is_monsoon and hosp["id"] in [1, 2]: 
            daily_load += np.random.randint(15, 25)  # Infectious surge
        elif is_heatwave:
            daily_load += np.random.randint(10, 20)  # Thermal stress surge
            
        # Hard limits clipping
        daily_load = max(10, min(98, daily_load))
        
        # Append clean dataset row mapping directly to target features
        data_rows.append({
            "hospital_id": hosp["id"],
            "month": month,
            "is_monsoon": is_monsoon,
            "is_heatwave": is_heatwave,
            "load_percentage": round(float(daily_load), 2)
        })

# Export dataset configuration
df = pd.DataFrame(data_rows)
df.to_csv(output_path, index=False)

print(f" Dataset generated successfully at: {output_path}")
print(f"Total Operational Records: {len(df)}")