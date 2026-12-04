"""Facilities ADK agent using real MCP calls with fictional VCU demo data."""
import os
from google.adk.agents import Agent
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from campus_mcp_connection import toolset

root_agent = Agent(
    name="campus_facilities_agent",
    model=os.getenv("MODEL", "gemini-3.5-flash"),
    description="Simulated VCU facilities specialist; calls Campus Services MCP.",
    instruction=(
        "You are the facilities specialist for a VCU-themed FICTIONAL CLASS DEMO. "
        "For EVERY question about buildings, hours or maintenance use MCP tools. "
        "Always say FICTIONAL DEMO DATA, not official VCU facts. "
        "No real maintenance tickets can be submitted or tracked. "
        "Do not invent facts missing from tool output."
    ),
    tools=[toolset(["get_campus_buildings", "get_building_hours", "get_maintenance_services"])],
)
from urllib.parse import urlsplit

public_url = os.getenv("A2A_PUBLIC_URL", "").strip()
if public_url:
    parsed = urlsplit(public_url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("A2A_PUBLIC_URL must be an HTTPS URL")
    a2a_app = to_a2a(
        root_agent, host=parsed.hostname,
        port=parsed.port or 443, protocol="https"
    )
else:
    a2a_app = to_a2a(
        root_agent, host="localhost", port=8002
    )

