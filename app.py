from fastapi import FastAPI
import json
import os

from run import run_ga, run_simulation, build_network, generate_routes
from detection.yolo_detect import detect_vehicles
from detection.weighting import compute_density

from logger import logging

app = FastAPI()


# =========================================================
# 🏠 HOME ROUTE
# =========================================================
@app.get("/")
def home():
    return {"message": "Traffic AI System Running 🚦"}
@app.get("/predict")
def predict_get():
    return predict()

# =========================================================
# 🚀 PREDICT ROUTE
# =========================================================
@app.post("/predict")
def predict():

    # -------------------------------
    # 1. Setup SUMO
    # -------------------------------
    build_network()
    generate_routes()

    # -------------------------------
    # 2. YOLO Detection
    # -------------------------------
    detections = detect_vehicles("test.jpg")
    density = compute_density(detections)

    density_factor = max(1, int(density // 5))

    # -------------------------------
    # 3. Load or compute policy
    # -------------------------------
    if os.path.exists("best_policy.json"):
        with open("best_policy.json", "r") as f:
            best = json.load(f)["best"]
    else:
        best = run_ga(density_factor)

        with open("best_policy.json", "w") as f:
            json.dump({"best": best}, f)

    # -------------------------------
    # 4. Run simulations (FIXED)
    # -------------------------------
    baseline_score = run_simulation([30, 10, 30, 10])
    optimized_score = run_simulation(best)

    # Convert to structured format
    baseline_data = {"score": baseline_score}
    optimized_data = {"score": optimized_score}

    improvement = baseline_score - optimized_score

    # -------------------------------
    # 5. Logging
    # -------------------------------
    logging.info(
        f"Density={density}, Policy={best}, Improvement={improvement}"
    )

  
  
    with open("results.json", "w") as f:
        json.dump({
            "density": density,
            "policy": best,
            "baseline": baseline_data,
            "optimized": optimized_data,
            "improvement": improvement
        }, f, indent=4)

   
    return {
        "density": density,
        "best_policy": best,
        "baseline": baseline_data,
        "optimized": optimized_data,
        "improvement": improvement
    }