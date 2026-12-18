from datetime import UTC, datetime, timedelta

from planner.domain.geo import haversine_miles, interpolate_eta, sample_miles
from planner.domain.ranking import rank_routes
from planner.domain.risk import checkpoint_risk

from .openmeteo import OpenMeteoClient
from .tomtom import TomTomClient

METERS_PER_MILE = 1609.344


def _full_geometry(route: dict) -> list[dict]:
    points: list[dict] = []
    for leg in route.get("legs", []):
        leg_points = leg.get("points", [])
        if leg_points:
            if points and points[-1] == leg_points[0]:
                points.extend(leg_points[1:])
            else:
                points.extend(leg_points)
    if not points:
        points = route.get("points", [])
    return points


def _cumulative_geometry(points: list[dict]) -> tuple[list[float], list[float], list[float]]:
    distances = [0.0]
    cumulative_meters = [0.0]
    cumulative_minutes = [0.0]
    for index in range(1, len(points)):
        segment = haversine_miles(points[index - 1]["latitude"], points[index - 1]["longitude"], points[index]["latitude"], points[index]["longitude"])
        cumulative_meters.append(cumulative_meters[-1] + segment * METERS_PER_MILE)
        distances.append(cumulative_meters[-1] / METERS_PER_MILE)
    return distances, cumulative_meters, cumulative_minutes


def _simplify(points: list[dict], max_points: int = 1500) -> list[dict]:
    if len(points) <= max_points:
        return points
    step = (len(points) - 1) / (max_points - 1)
    indices = {round(index * step) for index in range(max_points)}
    indices.update({0, len(points) - 1})
    return [points[index] for index in sorted(indices)]


def _hour_stamp(eta: datetime) -> int:
    return int(eta.astimezone(UTC).replace(minute=0, second=0, microsecond=0).timestamp())


def _nearest_hour_value(hourly: dict, stamp: int, key: str, nearest: bool = False) -> float:
    times = hourly.get("time", [])
    values = hourly.get(key)
    if values is None or len(times) != len(values):
        raise RuntimeError(f"Open-Meteo missing {key} data")
    if not times:
        raise RuntimeError("Open-Meteo returned no hourly timestamps")
    if nearest:
        index = min(range(len(times)), key=lambda item: abs(times[item] - stamp))
    else:
        index = next((item for item, time in enumerate(times) if time >= stamp), None)
        if index is None:
            raise RuntimeError("Open-Meteo forecast does not cover the requested ETA")
    value = values[index]
    if value is None:
        raise RuntimeError(f"Open-Meteo missing {key} value")
    return float(value)


async def plan(origin: dict, destination: dict, departure: datetime, load_weight_lb: float, interval_miles: int) -> dict:
    tomtom = TomTomClient()
    route_data = await tomtom.routes(origin, destination, departure.isoformat(), load_weight_lb)
    weather = OpenMeteoClient()
    routes = []

    now = datetime.now(UTC)
    if departure.astimezone(UTC) < now:
        raise ValueError("departureTime must not be in the past")

    for route_index, route in enumerate(route_data.get("routes", [])[:3], start=1):
        summary = route.get("summary", {})
        distance_miles = float(summary.get("lengthInMeters", 0)) / METERS_PER_MILE
        travel_seconds = float(summary.get("travelTimeInSeconds", 0))
        points = _full_geometry(route)
        if not points:
            continue

        distances, cumulative_meters, _ = _cumulative_geometry(points)
        cumulative_minutes = [0.0]
        cumulative_meters_per_minute = cumulative_meters[-1] / max(travel_seconds / 60, 1)
        for meter in cumulative_meters[1:]:
            cumulative_minutes.append(meter / max(cumulative_meters_per_minute, 0.001))

        mile_points = sample_miles(distance_miles, interval_miles)
        checkpoint_coordinates = []
        etas = []
        for mile in mile_points:
            target_meter = mile * METERS_PER_MILE
            for index in range(1, len(cumulative_meters)):
                if cumulative_meters[index] >= target_meter:
                    fraction = (target_meter - cumulative_meters[index - 1]) / max(cumulative_meters[index] - cumulative_meters[index - 1], 0.001)
                    start = points[index - 1]
                    end = points[index]
                    lat = start["latitude"] + fraction * (end["latitude"] - start["latitude"])
                    lon = start["longitude"] + fraction * (end["longitude"] - start["longitude"])
                    checkpoint_coordinates.append((lat, lon))
                    break
            else:
                checkpoint_coordinates.append((points[-1]["latitude"], points[-1]["longitude"]))
            etas.append(interpolate_eta(departure, mile, distances, cumulative_minutes))

        if not checkpoint_coordinates:
            continue

        max_eta = max(etas)
        horizon_limit = now + timedelta(hours=48)
        if max_eta.astimezone(UTC) > horizon_limit:
            raise ValueError("Departure plus trip time exceeds the 48-hour forecast horizon")

        desired_hours = sorted({_hour_stamp(eta) for eta in etas})
        weather_data = await weather.forecast(checkpoint_coordinates, desired_hours)
        if isinstance(weather_data, dict):
            weather_data = [weather_data]

        checkpoints = []
        for index, (lat, lon) in enumerate(checkpoint_coordinates):
            forecast = weather_data[min(index, len(weather_data) - 1)].get("hourly", {})
            stamp = _hour_stamp(etas[index])
            wind = _nearest_hour_value(forecast, stamp, "wind_speed_10m", nearest=True)
            rain_stamp_index = next((item for item, time in enumerate(forecast.get("time", [])) if time >= stamp), None)
            if rain_stamp_index is None:
                raise RuntimeError("Open-Meteo forecast does not cover the requested ETA")
            rain = float(forecast["rain"][rain_stamp_index]) + float(forecast["showers"][rain_stamp_index])
            snow = float(forecast["snowfall"][rain_stamp_index])
            level, reasons = checkpoint_risk(wind, rain, snow, load_weight_lb)
            checkpoints.append({
                "mile": round(mile_points[index], 1),
                "lat": lat,
                "lon": lon,
                "eta": etas[index].isoformat(),
                "windMph": wind,
                "rainInHr": rain,
                "snowInHr": snow,
                "level": level,
                "reasons": reasons,
            })

        routes.append({
            "id": f"route-{route_index}",
            "distanceMiles": round(distance_miles, 1),
            "durationMinutes": round(travel_seconds / 60),
            "geometry": {"type": "LineString", "coordinates": [[point["longitude"], point["latitude"]] for point in _simplify(points)]},
            "checkpoints": checkpoints,
        })

    ranked = rank_routes(routes)
    if not ranked:
        raise RuntimeError("TomTom returned no usable routes")
    best = ranked[0]
    no_travel = best["summary"]["milesByLevel"]["NoTravel"] > 0
    return {
        "resolvedOrigin": origin,
        "resolvedDestination": destination,
        "routes": ranked,
        "recommendation": {
            "routeId": best["id"],
            "safe": not no_travel,
            "reason": ("Do not travel at this time: consider delaying departure" if no_travel else best["rankReason"]),
        },
        "heatmap": {"bounds": None, "cols": 0, "rows": 0, "startTime": departure.isoformat(), "cells": []},
        "warnings": ["Heatmap frame generation is being finalized"] if len(ranked) < 3 else [],
    }
