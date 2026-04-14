def compute_density(detections):
    weights = {
        "car": 1.2,
        "motorcycle": 1.0,
        "bus": 3.5,
        "truck": 2.5
    }

    return sum(detections[k]*weights[k] for k in detections)