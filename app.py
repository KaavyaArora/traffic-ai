from fastapi import FastAPI
import json
import os

from run import run_ga, run_simulation, build_network, generate_routes
from detection.yolo_detect import detect_vehicles
from detection.weighting import compute_density

app = FastAPI()
from logger import logging
import json


@app.get("/")
def home():
    return {"message": "Traffic AI System Running 🚦"}


@app.post("/predict")
def predict():

    # Step 1: Setup SUMO (only once ideally)
    build_network()
    generate_routes()

    # Step 2: YOLO detection
    detections = detect_vehicles("test.jpg")
    density = compute_density(detections)

    density_factor = max(1, int(density // 5))

    # Step 3: Load or compute policy
    if os.path.exists("best_policy.json"):
        with open("best_policy.json", "r") as f:
            best = json.load(f)["best"]
    else:
        best = run_ga(density_factor)

        with open("best_policy.json", "w") as f:
            json.dump({"best": best}, f)

    # Step 4: Evaluate
    baseline_data = run_simulation([30, 10, 30, 10], return_details=True)
    optimized_data = run_simulation(best, return_details=True)
    
    logging.info(f"Density={density}, Policy={best}, Improvement={baseline_data['score'] - optimized_data['score']}")
    with open("results.json", "w") as f:
     json.dump({
        "density": density,
        "policy": best,
        "baseline": baseline_data,
        "optimized": optimized_data
    }, f, indent=4)
    return {
    "density": density,
    "best_policy": best,

    "baseline": baseline_data,
    "optimized": optimized_data,

    "improvement": baseline_data["score"] - optimized_data["score"]
}