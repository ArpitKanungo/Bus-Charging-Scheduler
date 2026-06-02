# Bus Charging Scheduler

A discrete-event simulation engine for scheduling electric bus fleets across a shared network of charging stations.

## Overview

This project tackles the logistical challenge of routing bi-directional electric bus fleets across a shared network of charging stations. Instead of relying on rigid, hardcoded scripts, the solution is built as a flexible event simulation engine — not a naive greedy approach. It separates physical constraints (battery limits, distances) from operational priorities (minimising wait times, keeping operators on schedule), allowing the system to scale naturally as business rules change.

## Project Structure

```
bus-scheduler/
├── data/                      # Auto-generated JSON scenario data
├── scheduler/                 # The core scheduling layer
│   ├── models.py              # Pydantic classes for strict data validation
│   ├── rules.py               # Scoring logic (soft & hard rules isolated here)
│   └── engine.py              # Discrete event simulation loop & priority queue
├── ui/                        # Presentation layer
│   ├── loaders.py             # Reads JSON data into Pydantic models
│   └── views.py               # Formats simulation logs into Pandas DataFrames
├── app.py                     # Streamlit application entry point
└── generate_scenarios.py      # Script to build the initial scenario datasets
```

## Getting Started

**1. Install dependencies**
```bash
pip install -r requirements.txt
```

**2. Generate scenario data**
```bash
python generate_scenarios.py
```

**3. Run the app**
```bash
streamlit run app.py
```

## Design Assumptions

The following assumptions were made to resolve ambiguities in the spec:

1. **Intelligent skipping** — A bus only charges if it mathematically cannot reach the next station. It skips charging if it has sufficient range, reducing unnecessary stops.

2. **Infinite endpoints** — Bengaluru and Kochi are terminal endpoints with slow chargers. They are assumed to have infinite capacity and do not require queue scheduling.

3. **No partial charging** — Charging is always exactly 25 minutes and always to full. A bus cannot charge for a partial duration (e.g. 5 minutes).

4. **Integer time scaling** — All clock times (e.g. `19:00`) are converted to absolute integers representing minutes from midnight (e.g. `1140`) during simulation. This avoids `datetime` complexity and ensures computational safety.

   ```
   19:00  →  19 × 60 + 0  =  1140 minutes
   07:30  →  7  × 60 + 30 =   450 minutes
   ```
