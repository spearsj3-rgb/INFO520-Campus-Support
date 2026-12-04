import os
import httpx
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor

from google.adk.agents import Agent
from google.adk.tools.agent_tool import AgentTool
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.auth.transport.requests import Request
from google.oauth2 import id_token


class CloudRunAuth(httpx.Auth):
    def __init__(self, audience):
        self.audience = audience

    def auth_flow(self, request):
        token = id_token.fetch_id_token(
            Request(), self.audience
        )
        request.headers["Authorization"] = f"Bearer {token}"
        yield request


def create_specialist(name, description, url):
    url = url.rstrip("/")

    if not url.startswith("https://"):
        raise ValueError(
            "Remote A2A services must use HTTPS"
        )

    client = httpx.AsyncClient(
        auth=CloudRunAuth(url),
        timeout=120.0,
    )

    HTTPXClientInstrumentor.instrument_client(client)

    return RemoteA2aAgent(
        name=name,
        description=description,
        agent_card=(
            (
                f"{url}/a2a/campus_dining_agent/.well-known/agent-card.json"
                if name == "dining_specialist"
                else f"{url}/.well-known/agent-card.json"
            )
        ),
        httpx_client=client,
    )


parking = create_specialist(
    "parking_specialist",
    "Handles fictional VCU parking questions.",
    os.environ["PARKING_AGENT_URL"],
)

facilities = create_specialist(
    "facilities_specialist",
    "Handles fictional VCU facilities questions.",
    os.environ["FACILITIES_AGENT_URL"],
)

specialists = [parking, facilities]

dining_url = os.getenv("DINING_AGENT_URL", "").strip()

if dining_url:
    dining = create_specialist(
        "dining_specialist",
        "Handles campus dining questions.",
        dining_url,
    )
    specialists.append(dining)


root_agent = Agent(
    name="campus_coordinator",
    model=os.getenv("MODEL", "gemini-3.5-flash"),
    description="VCU campus multi-agent coordinator.",
    instruction=(
        "You coordinate fictional campus assistance. "
        "When a user asks about multiple campus services, "
        "identify every relevant specialist and obtain a separate "
        "answer from each specialist. "
        "Use parking_specialist for parking questions, "
        "facilities_specialist for building and facilities questions, "
        "and dining_specialist for dining and menu questions when connected. "
        "For combined parking and dining questions, consult BOTH specialists. "
        "Wait for their results and combine the information into one answer. "
        "Do not ask Parking to answer dining questions or vice versa. "
        "If a specialist fails, explain which information is unavailable. "
        "All campus information is FICTIONAL DEMO DATA, not official VCU data. "
        "Never invent real-time availability, private student data, "
        "maintenance ticket status, or missing menu information."
    ),
    tools=[AgentTool(agent=agent) for agent in specialists],
)
