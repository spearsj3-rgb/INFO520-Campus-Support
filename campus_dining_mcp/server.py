"""Campus Dining MCP server backed by the bundled dining_data.json file."""
import json
import os
from pathlib import Path
from mcp.server.fastmcp import FastMCP

DATA_PATH = Path(__file__).resolve().parent / "dining_data.json"
mcp = FastMCP("Campus Information Dining", host="0.0.0.0", port=int(os.getenv("PORT", "8080")), stateless_http=True, json_response=True)


def _locations() -> list[dict]:
    with DATA_PATH.open(encoding="utf-8") as f:
        data = json.load(f)
    return data["dining_locations"]


def _find_location(location_name: str) -> dict | None:
    return next((place for place in _locations() if place["name"].casefold() == location_name.strip().casefold()), None)


@mcp.tool()
def get_dining_locations() -> list[dict]:
    """Return all campus dining location names and where they are located."""
    return [{"name": p["name"], "location": p["location"]} for p in _locations()]


@mcp.tool()
def get_dining_hours(location_name: str) -> dict:
    """Return weekday and weekend hours for a named dining location."""
    place = _find_location(location_name)
    if place is None:
        return {"error": f"Unknown dining location: {location_name}", "valid_locations": [p["name"] for p in _locations()]}
    return {"name": place["name"], "weekday_hours": place["weekday_hours"], "weekend_hours": place["weekend_hours"]}


@mcp.tool()
def get_menu(location_name: str) -> dict:
    """Return the available food items at a named dining location."""
    place = _find_location(location_name)
    if place is None:
        return {"error": f"Unknown dining location: {location_name}", "valid_locations": [p["name"] for p in _locations()]}
    return {"name": place["name"], "menu": place["menu"]}


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
