"""Campus facilities specialist, exposed via A2A on localhost:8002."""
import json
import os
from pathlib import Path
from google.adk.agents import Agent
from google.adk.a2a.utils.agent_to_a2a import to_a2a

DATA = json.loads(Path(__file__).with_name("data.json").read_text())


def list_campus_buildings() -> dict:
    """List campus buildings and their listed hours/services from the sample dataset."""
    return {"notice": DATA["notice"], "buildings": DATA["buildings"]}


def get_building_details(building_name: str) -> dict:
    """Return a particular building's listed hours and services."""
    match = next((x for x in DATA["buildings"] if x["name"].casefold() == building_name.strip().casefold()), None)
    return {"notice": DATA["notice"], "result": match or "Not found in dataset; do not guess."}

root_agent = Agent(
    name="campus_facilities_agent",
    model=os.getenv("MODEL", "gemini-3.5-flash"),
    description="Answers campus building, hours and facilities services questions from a local dataset.",
    instruction="You are the Campus Facilities Management Agent. Use tools to answer building hours and services questions. "
    "The dataset contains fictional DEMO examples; clearly disclose this when answering with them. "
    "There is NO live work-order/maintenance backend: do not claim to create tickets or repair requests. "
    "For an issue, explain the information needed for a real maintenance request.",
    tools=[list_campus_buildings, get_building_details],
)

a2a_app = to_a2a(root_agent, host="localhost", port=8002)
