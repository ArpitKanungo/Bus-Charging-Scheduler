import streamlit as st
import pandas as pd
from ui.loaders import load_scenario
from scheduler.engine import SimulationEngine
from ui.views import render_bus_timetable, render_station_view

st.set_page_config(page_title="Bus Charging Scheduler", layout="wide")
st.title("EV Bus Fleet Scheduler")

scenario_files = {
    "Scenario 1: Even Spacing": "data/scenario_1.json",
    "Scenario 2: Bunched Start": "data/scenario_2.json",
    "Scenario 3: Asymmetric Load": "data/scenario_3.json",
    "Scenario 4: Operator-heavy": "data/scenario_4.json",
    "Scenario 5: Worst Case Convergence": "data/scenario_5.json"
}

selected = st.selectbox("Select Scenario", list(scenario_files.keys()))
try:
    scenario = load_scenario(scenario_files[selected])
    with st.expander("View Input Data"):
        c1, c2 = st.columns([1, 2])
        c1.write("**Weights**")
        c1.json(scenario.weights.model_dump())
        df = pd.DataFrame([b.model_dump() for b in scenario.buses])
        df['time'] = df['departure_time_mins'].apply(lambda x: f"{x // 60:02d}:{x % 60:02d}")
        c2.write("**Buses**")
        c2.dataframe(df[['id', 'operator', 'direction', 'time']], height=200)
    st.divider()
    with st.spinner("Running Event Simulation..."):
        engine = SimulationEngine(scenario)
        bus_results, station_results = engine.run()
        render_bus_timetable(bus_results)
        render_station_view(station_results)
except FileNotFoundError:
    st.error("Data missing! Need to run `python generate_scenarios.py` first.")
