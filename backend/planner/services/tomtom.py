import os

import httpx


class TomTomError(RuntimeError):
    pass


class TomTomClient:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.getenv("TOMTOM_API_KEY")

    async def geocode(self, query: str) -> dict:
        if not self.api_key:
            raise TomTomError("TomTom API key is not configured")
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(
                f"https://api.tomtom.com/search/2/search/{query}.json",
                params={"key": self.api_key, "limit": 1, "countrySet": "US,CA"},
            )
        response.raise_for_status()
        results = response.json().get("results", [])
        if not results:
            raise TomTomError("Location could not be resolved")
        result = results[0]
        country = result.get("address", {}).get("countryCode")
        if country not in {"US", "CA"}:
            raise TomTomError("Only US and Canada locations are supported")
        position = result["position"]
        return {"lat": position["lat"], "lon": position["lon"], "label": result.get("address", {}).get("freeformAddress", query)}

    async def routes(self, origin: dict, destination: dict, departure_time: str, load_weight_lb: float) -> dict:
        if not self.api_key:
            raise TomTomError("TomTom API key is not configured")
        gross_weight_kg = round((load_weight_lb + 35000) * 0.4536)
        locations = f'{origin["lat"]},{origin["lon"]}:{destination["lat"]},{destination["lon"]}'
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                f"https://api.tomtom.com/routing/1/calculateRoute/{locations}/json",
                params={
                    "key": self.api_key,
                    "travelMode": "truck",
                    "vehicleCommercial": "true",
                    "vehicleWeight": gross_weight_kg,
                    "maxAlternatives": 2,
                    "departAt": departure_time,
                    "extendedRouteRepresentation": "travelTime",
                    "routeRepresentation": "polyline",
                },
            )
        response.raise_for_status()
        return response.json()
