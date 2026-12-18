from planner.domain.ranking import rank_routes


def test_ranking_uses_mile_weighted_average_and_tiebreaks():
    routes = [
        {"id": "a", "distanceMiles": 100, "durationMinutes": 120, "checkpoints": [{"mile": 0, "level": 0}, {"mile": 50, "level": 2}, {"mile": 100, "level": 0}]},
        {"id": "b", "distanceMiles": 100, "durationMinutes": 100, "checkpoints": [{"mile": 0, "level": 1}, {"mile": 100, "level": 1}]},
    ]
    ranked = rank_routes(routes)
    assert ranked[0]["id"] == "b"


def test_ranking_prefers_fewer_no_travel_miles():
    routes = [
        {"id": "long", "distanceMiles": 100, "durationMinutes": 60, "checkpoints": [{"mile": 0, "level": 4}, {"mile": 100, "level": 0}]},
        {"id": "short", "distanceMiles": 100, "durationMinutes": 90, "checkpoints": [{"mile": 0, "level": 0}, {"mile": 100, "level": 0}]},
    ]
    assert rank_routes(routes)[0]["id"] == "short"


def test_all_unsafe_recommendation_is_not_safe():
    routes = [{"id": "only", "distanceMiles": 10, "durationMinutes": 20, "checkpoints": [{"mile": 0, "level": 4}, {"mile": 10, "level": 4}]}]
    ranked = rank_routes(routes)
    assert ranked[0]["summary"]["milesByLevel"]["NoTravel"] > 0
