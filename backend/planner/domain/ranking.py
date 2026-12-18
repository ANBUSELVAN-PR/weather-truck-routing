from .risk import LEVEL_NAMES


def route_summary(route: dict) -> dict:
    checkpoints = sorted(route["checkpoints"], key=lambda point: point["mile"])
    distance = float(route["distanceMiles"])
    miles_by_level = {name: 0.0 for name in LEVEL_NAMES}

    if not checkpoints:
        return {"milesByLevel": miles_by_level, "averageRisk": 0.0, "worstLevel": 0}

    weighted_risk = 0.0
    for index, checkpoint in enumerate(checkpoints):
        previous_mile = checkpoints[index - 1]["mile"] if index > 0 else 0.0
        next_mile = checkpoints[index + 1]["mile"] if index + 1 < len(checkpoints) else distance
        start = (previous_mile + checkpoint["mile"]) / 2
        end = (checkpoint["mile"] + next_mile) / 2
        covered = max(0.0, min(distance, end) - max(0.0, start))
        level = int(checkpoint["level"])
        miles_by_level[LEVEL_NAMES[level]] += covered
        weighted_risk += covered * level

    average_risk = round(weighted_risk / distance, 2) if distance else 0.0
    return {
        "milesByLevel": {name: round(value, 1) for name, value in miles_by_level.items()},
        "averageRisk": average_risk,
        "worstLevel": max(int(point["level"]) for point in checkpoints),
    }


def rank_routes(routes: list[dict]) -> list[dict]:
    ranked = []
    for route in routes:
        copy = dict(route)
        summary = route_summary(copy)
        copy["summary"] = summary
        copy["_noTravelMiles"] = round(summary["milesByLevel"]["NoTravel"], 1)
        copy["_severeMiles"] = round(summary["milesByLevel"]["Severe"], 1)
        copy["_highMiles"] = round(summary["milesByLevel"]["High"], 1)
        ranked.append(copy)

    ranked.sort(key=lambda route: (
        route["_noTravelMiles"],
        route["_severeMiles"],
        route["_highMiles"],
        round(route["summary"]["averageRisk"], 2),
        round(float(route["durationMinutes"]), 1),
    ))

    for rank, route in enumerate(ranked, start=1):
        route["rank"] = rank
        if rank == 1:
            if route["_noTravelMiles"] > 0:
                route["rankReason"] = "NoTravel miles decide this route, and even this best option contains unsafe travel"
            elif route["_severeMiles"] > 0:
                route["rankReason"] = "Severe miles decide this route"
            elif route["_highMiles"] > 0:
                route["rankReason"] = "High miles decide this route"
            else:
                route["rankReason"] = "Average risk and duration decide this route"
        else:
            route["rankReason"] = "Selected as a safer or faster alternative"
        route.pop("_noTravelMiles", None)
        route.pop("_severeMiles", None)
        route.pop("_highMiles", None)
    return ranked
