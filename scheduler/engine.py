import heapq
import itertools
from scheduler.rules import needs_charging, select_next_bus


class SimulationEngine:
    def __init__(self, scenario):
        self.scenario = scenario
        self.events = []
        self.counter = itertools.count()
        self.time = 0
        self.route_forward = ["Bengaluru", "A", "B", "C", "D", "Kochi"]
        self.route_reverse = ["Kochi", "D", "C", "B", "A", "Bengaluru"]
        self.distances = {}

        for segment in scenario.network.segments:
            self.distances[(segment.from_station, segment.to_station)] = segment.distance_km
            self.distances[(segment.to_station, segment.from_station)] = segment.distance_km

        self.station_queues = {scene.id: [] for scene in scenario.network.stations if not scene.is_endpoint}
        self.station_chargers = {scene.id: None for scene in scenario.network.stations if not scene.is_endpoint}
        self.bus_states = {}
        self.station_logs = {scene.id: [] for scene in scenario.network.stations if not scene.is_endpoint}

    def _get_distance(self, location1, location2):
        return self.distances.get((location1, location2))

    def _get_route(self, direction):
        return self.route_forward if direction == "Bengaluru->Kochi" else self.route_reverse

    def run(self):
        for bus in self.scenario.buses:
            self.bus_states[bus.id] = {
                "id": bus.id, "operator": bus.operator, "direction": bus.direction,
                "departure_time": bus.departure_time_mins, "battery": bus.battery_range_km,
                "current_station": self._get_route(bus.direction)[0],
                "timeline": [], "total_wait": 0, "charge_time": bus.charge_time_mins,
                "arrival_time_at_station": 0
            }
            self._schedule_next_arrival(self.bus_states[bus.id], bus.departure_time_mins)

        while self.events:
            self.time, _, event_type, bus_id, data = heapq.heappop(self.events)
            bus = self.bus_states[bus_id]
            if event_type == "ARRIVE":
                bus["battery"] -= data["distance"]
                bus["current_station"] = data["station"]
                if data["station"] in ["Bengaluru", "Kochi"]:
                    bus["timeline"].append({"type": "arrive_end", "station": data["station"], "time": self.time})
                    continue
                route = self._get_route(bus["direction"])
                idx = route.index(bus["current_station"])
                next_st = route[idx + 1] if idx + 1 < len(route) else None
                next_next_st = route[idx + 2] if idx + 2 < len(route) else None
                distance1 = self._get_distance(bus["current_station"], next_st) if next_st else None
                distance2 = self._get_distance(next_st, next_next_st) if next_next_st else None
                if needs_charging(bus["battery"], distance1, distance2):
                    bus["arrival_time_at_station"] = self.time
                    self.station_queues[data["station"]].append(bus)
                    self._process_station(data["station"])
                else:
                    bus["timeline"].append({"type": "skip", "station": data["station"], "time": self.time})
                    self._schedule_next_arrival(bus, self.time)

            elif event_type == "FINISH_CHARGE":
                station_id = data["station"]
                bus["battery"] = 240.0
                self.station_chargers[station_id] = None
                bus["timeline"].append(
                    {"type": "charge", "station": station_id, "time": self.time, "wait": data["wait"]})
                self._schedule_next_arrival(bus, self.time)
                self._process_station(station_id)

        return self.bus_states, self.station_logs

    def _schedule_next_arrival(self, bus, current_time):
        route = self._get_route(bus["direction"])
        idx = route.index(bus["current_station"])
        if idx + 1 < len(route):
            next_station = route[idx + 1]
            dist = self._get_distance(bus["current_station"], next_station)
            count = next(self.counter)
            heapq.heappush(self.events, (
                current_time + dist, count, "ARRIVE", bus["id"], {"station": next_station, "distance": dist}))

    def _process_station(self, station_id):
        if self.station_chargers[station_id] is None and self.station_queues[station_id]:
            best_bus = select_next_bus(self.station_queues[station_id], self.scenario.weights, self.time)
            self.station_queues[station_id] = [b for b in self.station_queues[station_id] if b["id"] != best_bus["id"]]
            self.station_chargers[station_id] = best_bus["id"]
            wait_time = self.time - best_bus["arrival_time_at_station"]
            best_bus["total_wait"] += wait_time
            end_charge = self.time + best_bus["charge_time"]
            self.station_logs[station_id].append({
                "Bus ID": best_bus["id"], "Operator": best_bus["operator"],
                "Start Time": f"{int(self.time) // 60:02d}:{int(self.time) % 60:02d}",
                "Wait (min)": round(wait_time, 1),
                "End Time": f"{int(end_charge) // 60:02d}:{int(end_charge) % 60:02d}"
            })
            count = next(self.counter)
            heapq.heappush(self.events, (
                end_charge, count, "FINISH_CHARGE", best_bus["id"], {"station": station_id, "wait": wait_time}))
