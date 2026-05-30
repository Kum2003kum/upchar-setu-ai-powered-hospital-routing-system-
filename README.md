# Upchar Setu: AI-Powered Hospital Routing System

**Upchar Setu** is a smart, machine-learning-driven emergency response and resource allocation engine designed to optimize patient routing to hospitals based on predictive live capacity and real-time geographic data.

---

## Key Features

* **Smart Occupancy Prediction (ML):** Predicts hospital bed occupancy loads dynamically by analyzing seasonal variations, monsoon impacts, and extreme heatwave spikes using a trained Machine Learning model.
* **Dynamic Divert Management:** Automatically triggers alternate hospital routing recommendations if the targeted facility's predicted load exceeds critical capacity (85%+).
* **Live Location Tracking:** Seamlessly integrates with the user's live GPS/Map coordinates to map the quickest and most optimal route.
* **Universal Maps Navigation:** Generates clean, production-grade direct navigation routes mapping patient endpoints straight to the hospital compound.

---

## Tech Stack

* **Backend:** FastAPI (Python), Uvicorn ASGI
* **Machine Learning:** Pandas, Scikit-Learn, Pickle Engine
* **Database:** SQLite3
* **Frontend:** HTML5, Tailwind CSS, Leaflet.js Maps API, Google Maps Redirection Protocol