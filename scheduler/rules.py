from typing import Optional


def needs_charging(current_battery: float, distance_to_next: Optional[float],
                   distance_to_further_next: Optional[float]) -> bool:
    # At the endpoint, we do not need to charge.
    if distance_to_next is None:
        return False

    # Checking if we can reach the next station and the next one as well.
    if distance_to_further_next is None:
        return current_battery < distance_to_next

    if current_battery < (distance_to_next + distance_to_further_next):
        return True

    return False


def select_next_bus(queue: list, weights, current_time: int) -> dict:
    best_bus = None
    lowest_score = float('inf')

    for bus in queue:
        wait_time = current_time - bus['arrival_time_at_station']
        time_on_road = current_time - bus["departure_time"]
        # Penalties minimization
        individual_penalty = - (wait_time * weights.individual_wait)
        operation_penalty = - (wait_time * (weights.operator_smoothness * 0.5))
        overall_penalty = - (time_on_road * weights.overall_network * 0.1)
        total_score = individual_penalty + operation_penalty + overall_penalty

        if total_score < lowest_score:
            lowest_score = total_score
            best_bus = bus

    return best_bus
