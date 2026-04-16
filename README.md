# Traffic-AI

An intelligent traffic signal optimization system that combines YOLOv8 vehicle detection, a Genetic Algorithm (GA) optimizer, and SUMO traffic simulation to minimize intersection wait times and improve traffic flow in real time.


## How It Works

The system operates in a four-stage pipeline:

1. **Vehicle Detection** — YOLOv8 (`yolov8n.pt`) analyzes a traffic camera image and detects vehicles from four directions (North, South, East, West).
2. **Density Computation** — Detected vehicles are weighted to compute a traffic density score per lane.
3. **Policy Optimization** — A Genetic Algorithm evolves optimal green-light durations for each signal phase (NS straight, NS left, EW straight, EW left) based on the density.
4. **SUMO Simulation** — The optimized policy is validated against a fixed baseline `[30, 10, 30, 10]` using SUMO, a microscopic traffic simulator. Results (average trip duration and waiting time) are compared and saved.

A FastAPI server exposes a `/predict` endpoint that runs the full pipeline on demand.


## Getting Started

### Prerequisites

- Python 3.9+
- [SUMO](https://sumo.dlr.de/docs/Installing/index.html) (with `sumo` and `netconvert` in PATH)
- pip packages (see `requirements.txt`)

### Installation

```bash
git clone https://github.com/anshmehta337/traffic-ai.git
cd traffic-ai
pip install -r requirements.txt
```

### Run the API Server

```bash
uvicorn app:app --reload
```

Then visit `http://localhost:8000/predict` (GET or POST) to trigger the full pipeline.

### Run Directly

```bash
python run.py
```

### Docker

```bash
docker build -t traffic-ai .
docker run -p 8000:8000 traffic-ai
```

---

## API Reference

### `GET /`
Health check.
```json
{ "message": "Traffic AI System Running" }
```

### `GET /predict` or `POST /predict`
Runs the full detection, optimization, and simulation pipeline.

**Response:**
```json
{
  "density": 12.5,
  "best_policy": [45, 15, 35, 10],
  "baseline": { "score": -87.4 },
  "optimized": { "score": -61.2 },
  "improvement": 26.2
}
```

---

## Genetic Algorithm Details

| Parameter     | Value   |
|---------------|---------|
| Population    | 10      |
| Generations   | 8       |
| Yellow time   | 4s      |
| Min green     | 10s     |
| Max green     | 60s     |
| Valid cycle   | 60-180s |

The fitness function minimizes:
```
score = 0.7 x avg_trip_duration + 0.3 x avg_waiting_time
```

---

## Dependencies

- `fastapi` + `uvicorn` — REST API
- `ultralytics` — YOLOv8 inference
- `numpy` — numerical operations
- `sumo` (system) — traffic microsimulation

---

## Contributors

| Name | GitHub |
|------|--------|
| Ansh Mehta | [@anshmehta337](https://github.com/anshmehta337) |
| Kaavya Arora | [@KaavyaArora](https://github.com/KaavyaArora) |

---

## License

This project is open source. Feel free to fork, extend, and contribute.
