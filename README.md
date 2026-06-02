# Bus Charging Scheduler

# Overview
It is a discrete-event simulation scheduler for electric bus routing, built entirely in Python and hosted on Streamlit.
This project tackles the logistical challenge of routing bi-directional electric bus fleets across a shared network of charging stations.
Instead of relying on rigid, hardcoded scripts, this solution is built as a flexible event simulation engine not the naive greedy approach. 
It separates physical constraints (battery limits, distances) from operational priorities (minimizing wait times, keeping operators on schedule), allowing the system to scale naturally as business rules change.

# Structure of the project

bus-scheduler/
├── data/                  # Auto-generated JSON scenario
├── scheduler/             # The Scheduling Layer
│   ├── models.py          # Pydantic classes (Strict data validation)
│   ├── rules.py           # Scoring logic (Soft & Hard rules isolated here)
│   └── engine.py          # The Discrete Event Simulation loop and priority queue
├── ui/                    # Presentation Layer
│   ├── loaders.py         # Reads JSON into Pydantic models defined in models.py
│   └── views.py           # Formats simulation logs into Pandas dataFrames
├── app.py                 # Streamlit entry point
└── generate_scenarios.py  # Script to build the initial datasets

# To run the application locally
1. Install dependencies: `pip install -r requirements.txt`
2. Generate scenario data: `python generate_scenarios.py` (for generating the data->scenarios)
3. Start the app: `streamlit run app.py`
 
# Assumptions
To resolve ambiguities in the spec, the following assumptions were made:

1. **Intelligent Skipping**: A bus only must charge if it mathematically cannot reach the immediate next station. It won't charge if it has enough range, reducing unnecessary station charging.
2. **Infinite Endpoints**: Bengaluru and Kochi are endpoints with slow chargers. They are assumed to have infinite capacity and do not require queue scheduling.
3. **No Partial Charging**: As per the strict rules, charging is always exactly 25 minutes and always to full. A bus cannot charge for 5 minutes.
4. **Integer Time Scaling**: For computational safety and to avoid complex datetime, all clock times (e.g., 19:00) are converted to absolute integers (1140 minutes from midnight) during the simulation.