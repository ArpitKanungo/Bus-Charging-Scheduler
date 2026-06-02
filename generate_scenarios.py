import json
import os

os.makedirs("data", exist_ok=True)
base_network = {
    "route_name": "Bengaluru-Kochi",
    "stations": [
        {"id": "Bengaluru", "chargers": 99, "is_endpoint": True},
        {"id": "A", "chargers": 1, "is_endpoint": False},
        {"id": "B", "chargers": 1, "is_endpoint": False},
        {"id": "C", "chargers": 1, "is_endpoint": False},
        {"id": "D", "chargers": 1, "is_endpoint": False},
        {"id": "Kochi", "chargers": 99, "is_endpoint": True}
    ],
    "segments": [
        {"from_station": "Bengaluru", "to_station": "A", "distance_km": 100},
        {"from_station": "A", "to_station": "B", "distance_km": 120},
        {"from_station": "B", "to_station": "C", "distance_km": 100},
        {"from_station": "C", "to_station": "D", "distance_km": 120},
        {"from_station": "D", "to_station": "Kochi", "distance_km": 100}
    ]
}


def to_mins(hhmm):
    h, m = map(int, hhmm.split(':'))
    return h * 60 + m


def make_bus(i, op, dir, time):
    return {"id": f"bus-{'BK' if 'Bengaluru' in dir else 'KB'}-{i:02d}", "operator": op, "direction": dir,
            "departure_time_mins": to_mins(time)}


# SCENARIO 1: Even Spacing
s1_buses = []
times_1 = ["19:00", "19:15", "19:30", "19:45", "20:00", "20:15", "20:30", "20:45", "21:00", "21:15"]
ops_bk_1 = ["kpn", "freshbus", "flixbus", "kpn", "freshbus", "flixbus", "kpn", "freshbus", "flixbus", "kpn"]
ops_kb_1 = ["freshbus", "flixbus", "kpn", "freshbus", "flixbus", "kpn", "freshbus", "flixbus", "kpn", "freshbus"]
for i in range(10):
    s1_buses.append(make_bus(i + 1, ops_bk_1[i], "Bengaluru->Kochi", times_1[i]))
for i in range(10):
    s1_buses.append(make_bus(i + 1, ops_kb_1[i], "Kochi->Bengaluru", times_1[i]))

# SCENARIO 2: Bunched Start
s2_buses = []
times_2 = ["19:00", "19:08", "19:16", "19:24", "19:32", "19:40", "19:48", "20:03", "20:18", "20:33"]
for i in range(10):
    s2_buses.append(make_bus(i + 1, ops_bk_1[i], "Bengaluru->Kochi", times_2[i]))
for i in range(10):
    s2_buses.append(make_bus(i + 1, ops_kb_1[i], "Kochi->Bengaluru", times_2[i]))

# SCENARIO 3: Asymmetric load
s3_buses = []
for i in range(10):
    s3_buses.append(make_bus(i + 1, ops_bk_1[i], "Bengaluru->Kochi", times_1[i]))
times_3_kb = ["19:00", "19:35", "20:10", "20:45"]
for i in range(4):
    s3_buses.append(make_bus(i + 1, ops_kb_1[i], "Kochi->Bengaluru", times_3_kb[i]))

# SCENARIO 4: Operator Heavy
s4_buses = []
ops_bk_4 = ["kpn", "kpn", "kpn", "kpn", "kpn", "kpn", "kpn", "kpn", "freshbus", "flixbus"]
for i in range(10):
    s4_buses.append(make_bus(i + 1, ops_bk_4[i], "Bengaluru->Kochi", times_1[i]))
for i in range(10):
    s4_buses.append(make_bus(i + 1, ops_kb_1[i], "Kochi->Bengaluru", times_1[i]))

# SCENARIO 5: Worst case convergence
s5_buses = []
times_5 = ["19:00", "19:08", "19:16", "19:24", "19:32", "19:40", "19:48", "19:56", "20:04", "20:12"]
for i in range(10):
    s5_buses.append(make_bus(i + 1, ops_bk_1[i], "Bengaluru->Kochi", times_5[i]))
for i in range(10):
    s5_buses.append(make_bus(i + 1, ops_kb_1[i], "Kochi->Bengaluru", times_5[i]))

scenarios = [
    (1, s1_buses, {"individual_wait": 1.0, "operator_smoothness": 1.0, "overall_network": 1.0}),
    (2, s2_buses, {"individual_wait": 1.0, "operator_smoothness": 1.0, "overall_network": 1.0}),
    (3, s3_buses, {"individual_wait": 1.0, "operator_smoothness": 1.0, "overall_network": 1.0}),
    (4, s4_buses, {"individual_wait": 1.0, "operator_smoothness": 2.0, "overall_network": 1.0}),
    (5, s5_buses, {"individual_wait": 1.0, "operator_smoothness": 1.0, "overall_network": 1.0})
]

for idx, buses, weights in scenarios:
    data = {
        "scenario_name": f"Scenario {idx}",
        "weights": weights,
        "network": base_network,
        "buses": buses
    }
    with open(f"data/scenario_{idx}.json", "w") as f:
        json.dump(data, f, indent=2)

print("Generated all 5 JSON scenario files in the /data folder!")
