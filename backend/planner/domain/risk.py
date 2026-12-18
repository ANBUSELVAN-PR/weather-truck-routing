LOW, MODERATE, HIGH, SEVERE, NO_TRAVEL = range(5)
LEVEL_NAMES = ["Low", "Moderate", "High", "Severe", "NoTravel"]


def wind_level(wind_mph: float) -> int:
    if wind_mph >= 55:
        return NO_TRAVEL
    if wind_mph >= 45:
        return SEVERE
    if wind_mph >= 35:
        return HIGH
    if wind_mph >= 25:
        return MODERATE
    return LOW


def rain_level(rain_in_hr: float) -> int:
    if rain_in_hr > 1:
        return NO_TRAVEL
    if rain_in_hr >= 0.50:
        return SEVERE
    if rain_in_hr >= 0.25:
        return HIGH
    if rain_in_hr >= 0.10:
        return MODERATE
    return LOW


def snow_level(snow_in_hr: float) -> int:
    if snow_in_hr > 3:
        return NO_TRAVEL
    if snow_in_hr >= 2:
        return SEVERE
    if snow_in_hr >= 1:
        return HIGH
    if snow_in_hr >= 0.5:
        return MODERATE
    return LOW


def checkpoint_risk(wind_mph: float, rain_in_hr: float, snow_in_hr: float, load_weight_lb: float) -> tuple[int, list[str]]:
    reasons: list[str] = []

    if wind_mph >= 55:
        wind = NO_TRAVEL
        reasons.append("Wind is 55 mph or greater")
    elif 45 <= wind_mph < 55 and load_weight_lb > 30000:
        wind = NO_TRAVEL
        reasons.append("Wind is 45-55 mph with load over 30,000 lb")
    elif 35 <= wind_mph < 45 and load_weight_lb > 40000:
        wind = SEVERE
        reasons.append("Wind is 35-45 mph with load over 40,000 lb")
    else:
        wind = wind_level(wind_mph)
        if wind:
            reasons.append(f"Wind is {wind_mph:.1f} mph")

    rain = rain_level(rain_in_hr)
    if rain:
        reasons.append(f"Rain is {rain_in_hr:.2f} in/hr")

    snow = snow_level(snow_in_hr)
    if snow:
        reasons.append(f"Snow is {snow_in_hr:.2f} in/hr")

    level = max(wind, rain, snow)
    if not reasons:
        reasons.append("No elevated weather risk")
    return level, reasons
