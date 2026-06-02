import pandas as pd
import streamlit as st


def format_time(mins):
    return f"{int(mins) // 60:02d}:{int(mins) % 60:02d}"


def render_bus_timetable(bus_states):
    data = []
    for bus_id, state in bus_states.items():
        log_str = []
        final_arrival = "N/A"
        for event in state["timeline"]:
            if event["type"] == "charge":
                log_str.append(f"{event['station']} (Waited {event['wait']}min)")
            elif event["type"] == "skip":
                log_str.append(f"{event['station']}")
            elif event["type"] == "arrive_end":
                final_arrival = format_time(event["time"])

        data.append({
            "Bus ID": state["id"],
            "Operator": state["operator"],
            "Departs": format_time(state["departure_time"]),
            "Wait (m)": state["total_wait"],
            "Arrival": final_arrival,
            "Plan": " ➔ ".join(log_str)
        })

    st.subheader("Per-Bus Timetable")
    st.dataframe(pd.DataFrame(data), width="stretch", hide_index=True)


def render_station_view(station_logs):
    st.subheader("Per-Station Charging Orders")
    cols = st.columns(4)
    for idx, (station, logs) in enumerate(station_logs.items()):
        with cols[idx]:
            st.markdown(f"**Station {station}**")
            if not logs:
                st.info("No charges.")
            else:
                st.dataframe(pd.DataFrame(logs), hide_index=True)
