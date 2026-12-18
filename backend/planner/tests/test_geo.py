from datetime import UTC, datetime, timedelta

from planner.domain.geo import haversine_miles, interpolate_eta, sample_miles


def test_haversine_known_distance():
    miles = haversine_miles(40.7128, -74.0060, 34.0522, -118.2437)
    assert 2440 < miles < 2460


def test_sample_miles_includes_zero_every_interval_and_destination():
    assert sample_miles(100, 25) == [0.0, 25.0, 50.0, 75.0, 100.0]
    assert sample_miles(7, 10) == [0.0, 7.0]


def test_eta_interpolation_uses_cumulative_times():
    departure = datetime(2026, 1, 1, 8, 0, tzinfo=UTC)
    cumulative = [0.0, 30.0, 90.0]
    distances = [0.0, 30.0, 60.0]
    eta = interpolate_eta(departure, 45.0, distances, cumulative)
    assert eta == departure + timedelta(minutes=60)
