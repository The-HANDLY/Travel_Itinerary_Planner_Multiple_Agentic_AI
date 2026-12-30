"""Read-only tools. Cost values are assumptions, never claimed as live quotes."""
import requests


def web_search(query: str, max_results: int = 4) -> list[dict]:
    from ddgs import DDGS
    rows = DDGS(timeout=12).text(query, max_results=max_results)
    return [{"title": str(r.get("title", ""))[:180], "url": str(r.get("href", ""))[:500], "snippet": str(r.get("body", ""))[:450]} for r in (rows or [])]


def weather_forecast(city: str) -> dict:
    location = requests.get("https://geocoding-api.open-meteo.com/v1/search", params={"name": city, "count": 1}, timeout=12)
    location.raise_for_status()
    places = location.json().get("results", [])
    if not places:
        raise ValueError("Destination was not found by weather geocoding")
    place = places[0]
    response = requests.get("https://api.open-meteo.com/v1/forecast", params={"latitude": place["latitude"], "longitude": place["longitude"], "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max", "forecast_days": 7, "timezone": "auto"}, timeout=12)
    response.raise_for_status()
    return {"matched_location": f'{place["name"]}, {place.get("country", "")}', "daily": response.json().get("daily", {})}


def calculate_budget(days: int, people: int, hotel_per_night: float, food_per_person_day: float, local_transport_day: float, activities_person_day: float, round_trip_total: float) -> dict:
    if not 1 <= days <= 21 or not 1 <= people <= 20:
        raise ValueError("Days must be 1-21 and travelers 1-20")
    amounts = [hotel_per_night, food_per_person_day, local_transport_day, activities_person_day, round_trip_total]
    if any(v < 0 or v > 10_000_000 for v in amounts):
        raise ValueError("Cost assumptions must be nonnegative and reasonable")
    # One shared accommodation cost per night and shared local transport per day.
    items = {"accommodation": max(0, days - 1) * hotel_per_night, "food": days * people * food_per_person_day, "local_transport": days * local_transport_day, "activities": days * people * activities_person_day, "round_trip_transport": round_trip_total}
    return {"components": {k: round(v, 2) for k, v in items.items()}, "total": round(sum(items.values()), 2), "currency": "INR", "basis": "USER-EDITABLE ASSUMPTIONS, NOT LIVE QUOTES", "excludes": "Visa, insurance, taxes not entered, and unexpected expenses"}
