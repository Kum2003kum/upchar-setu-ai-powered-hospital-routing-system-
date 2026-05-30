import pandas as pd
import numpy as np
import os
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

print("====================================================")
print("  Upchar Setu ML Pipeline: Optimization Pipeline    ")
print("====================================================")

# Resolving absolute pathing environment variables
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, "historical_hospital_data.csv")
model_path = os.path.join(BASE_DIR, "hospital_load_model.pkl")

if not os.path.exists(csv_path):
    print(f"❌ Execution Error: Source dataset missing at '{csv_path}'. Run data_gen.py first.")
    exit(1)

# Loading localized historical analytics records
df = pd.read_csv(csv_path)

# Segmenting predictive features and target criteria variables
X = df[['hospital_id', 'month', 'is_monsoon', 'is_heatwave']]
y = df['load_percentage']  # Synced perfectly with updated data generator output

# Standard 80-20 train-test ratio distribution setup
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"[INFO] Dataset segmented successfully. Training Rows: {len(X_train)} | Test Validation Rows: {len(X_test)}")

# Initializing Ensemble RandomForest Model Architecture
print("[INFO] Initializing model fit and feature pattern mapping...")
model = RandomForestRegressor(n_estimators=50, random_state=42)
model.fit(X_train, y_train)

# Evaluation Pipeline using Mean Absolute Error metrics
predictions = model.predict(X_test)
mae = mean_absolute_error(y_test, predictions)
print(f"[SUCCESS] Model convergence achieved. Validation Mean Absolute Error (MAE): {mae:.4f}%")

# Binary serialization deployment
with open(model_path, "wb") as file:
    pickle.dump(model, file)

print(f"[SUCCESS] Serialized core model engine exported securely to: {model_path}\n")