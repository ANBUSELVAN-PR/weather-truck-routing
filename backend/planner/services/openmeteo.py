import asyncio
import time

import httpx


class OpenMeteoError(RuntimeError):
    pass


class OpenMeteoClient:
    def __init__(self):
        self.cache: dict[tuple, tuple[float, dict | list]] = {}

    async def forecast(self, coordinates: list[tuple[float, float]], desired_hours: list[int]) -> dict | list:
        unique = []
        for lat, lon in coordinates:
            point = (round(lat, 3), round(lon, 3))
            if point not in unique:
                unique.append(point)

        cache_key = (tuple(unique), tuple(desired_hours))
        cached = self.cache.get(cache_key)
        if cached and time.monotonic() - cached[0] < 1800:
            return cached[1]

        params = {
            "latitude": ",".join(str(lat) for lat, _ in unique),
            "longitude": ",".join(str(lon) for _, lon in unique),
            "hourly": "wind_speed_10m,rain,showers,snowfall",
            "wind_speed_unit": "mph",
            "precipitation_unit": "inch",
            "timezone": "UTC",
            "timeformat": "unixtime",
        }

        last_error = None
        for attempt in range(4):
            try:
                async with httpx.AsyncClient(timeout=20) as client:
                    response = await client.get("https://api.open-meteo.com/v1/forecast", params=params)
                if response.status_code in {429, 500, 502, 503, 504}:
                    last_error = response
                    await asyncio.sleep(0.5 * (2 ** attempt))
                    continue
                response.raise_for_status()
                data = response.json()
                if isinstance(data, dict) and data.get("error"):
                    raise OpenMeteoError(data.get("reason", "Open-Meteo returned an error"))
                self.cache[cache_key] = (time.monotonic(), data)
                return data
            except httpx.HTTPError as error:
                last_error = error
                await asyncio.sleep(0.5 * (2 ** attempt))

        raise OpenMeteoError(f"Open-Meteo request failed: {last_error}")
