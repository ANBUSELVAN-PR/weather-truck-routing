import respx
from httpx import Response

from planner.services.openmeteo import OpenMeteoClient
from planner.services.tomtom import TomTomClient


@respx.mock
async def test_tomtom_geocode_returns_us_position():
    route = respx.get("https://api.tomtom.com/search/2/search/Dallas.json").mock(
        return_value=Response(200, json={"results": [{"position": {"lat": 32.7767, "lon": -96.7970}, "address": {"countryCode": "US"}}]})
    )
    client = TomTomClient("test-key")
    result = await client.geocode("Dallas")
    assert route.called
    assert result["lat"] == 32.7767


@respx.mock
async def test_openmeteo_handles_multiple_locations():
    route = respx.get("https://api.open-meteo.com/v1/forecast").mock(
        return_value=Response(200, json=[
            {"hourly": {"time": [1770000000, 1770003600], "wind_speed_10m": [20, 30], "rain": [0, 0.1], "showers": [0, 0], "snowfall": [0, 0]}}
        ])
    )
    client = OpenMeteoClient()
    result = await client.forecast([(32.7767, -96.7970)], [1770000000, 1770003600])
    assert route.called
    assert len(result) == 1
