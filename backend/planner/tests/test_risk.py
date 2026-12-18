import pytest

from planner.domain.risk import checkpoint_risk, rain_level, snow_level, wind_level


@pytest.mark.parametrize(("wind", "expected"), [(24.9, 0), (25, 1), (35, 2), (45, 3), (55, 4)])
def test_wind_boundaries(wind, expected):
    assert wind_level(wind) == expected


@pytest.mark.parametrize(("rain", "expected"), [(0.09, 0), (0.10, 1), (0.25, 2), (0.50, 3), (1.00, 3), (1.01, 4)])
def test_rain_boundaries(rain, expected):
    assert rain_level(rain) == expected


@pytest.mark.parametrize(("snow", "expected"), [(0.49, 0), (0.5, 1), (1.0, 2), (2.0, 3), (3.0, 3), (3.01, 4)])
def test_snow_boundaries(snow, expected):
    assert snow_level(snow) == expected


@pytest.mark.parametrize(("wind", "load", "expected"), [(55, 30000, 4), (45, 30000, 3), (45, 30001, 4), (35, 40000, 2), (35, 40001, 3), (25, 80000, 1)])
def test_load_wind_overrides(wind, load, expected):
    level, _reasons = checkpoint_risk(wind, 0, 0, load)
    assert level == expected
