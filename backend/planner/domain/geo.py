import math
from datetime import datetime, timedelta

EARTH_RADIUS_MILES = 3958.8


def haversine_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * EARTH_RADIUS_MILES * math.asin(min(1.0, math.sqrt(a)))


def sample_miles(distance_miles: float, interval_miles: int) -> list[float]:
    points = [0.0]
    mile = float(interval_miles)
    while mile < distance_miles:
        points.append(mile)
        mile += interval_miles
    if not math.isclose(distance_miles, 0.0):
        points.append(round(distance_miles, 6))
    return points


def interpolate_eta(departure: datetime, target_mile: float, distances_miles: list[float], cumulative_minutes: list[float]) -> datetime:
    if target_mile <= distances_miles[0]:
        minutes = cumulative_minutes[0]
    elif target_mile >= distances_miles[-1]:
        minutes = cumulative_minutes[-1]
    else:
        for index in range(1, len(distances_miles)):
            if target_mile <= distances_miles[index]:
                previous_distance = distances_miles[index - 1]
                following_distance = distances_miles[index]
                fraction = (target_mile - previous_distance) / (following_distance - previous_distance)
                minutes = cumulative_minutes[index - 1] + fraction * (cumulative_minutes[index] - cumulative_minutes[index - 1])
                break
        else:
            minutes = cumulative_minutes[-1]
    return departure + timedelta(minutes=minutes)
