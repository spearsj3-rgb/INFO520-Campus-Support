import os

import asyncio
import httpx
import google.auth
from google.auth import impersonated_credentials
from google.auth.transport.requests import Request

from google.auth import compute_engine

if os.getenv('K_SERVICE'):
    credentials = compute_engine.IDTokenCredentials(
        Request(),
        target_audience='https://campus-dining-mcp-454819635347.us-central1.run.app',
        use_metadata_identity_endpoint=True
    )
else:
    source_credentials, _ = google.auth.default(
        scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )

    target_credentials = impersonated_credentials.Credentials(
        source_credentials=source_credentials,
        target_principal="dining-agent-sa@info-520-capstone-project-jsnk.iam.gserviceaccount.com",
        target_scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )

    credentials = impersonated_credentials.IDTokenCredentials(
        target_credentials=target_credentials,
        target_audience="https://campus-dining-mcp-454819635347.us-central1.run.app",
        include_email=True
    )

async def authenticate_request(request):
    headers = {}
    await asyncio.to_thread(
        credentials.before_request,
        Request(),
        request.method,
        str(request.url),
        headers
    )
    request.headers.update(headers)

def create_authenticated_client(headers=None, timeout=None, auth=None):
    return httpx.AsyncClient(
        headers=headers,
        timeout=timeout,
        auth=auth,
        event_hooks={"request": [authenticate_request]}
    )

from google.adk.agents.llm_agent import Agent
from google.adk.tools.mcp_tool.mcp_toolset import (
    MCPToolset,
    StreamableHTTPConnectionParams
)

mcp_url = os.getenv("CAMPUS_MCP_URL")

tools = []

if mcp_url:
    tools.append(
        MCPToolset(
            connection_params=StreamableHTTPConnectionParams(
                url=mcp_url,
                httpx_client_factory=create_authenticated_client
            ),
            tool_filter=[
                "get_dining_locations",
                "get_dining_hours",
                "get_menu"
            ]
        )
    )

root_agent = Agent(
    model='gemini-3.5-flash',
    name='campus_dining_agent',
    description='Assists students with campus dining information.',
    instruction='''
    You are a Campus Dining Agent.

    Your responsibilities are to help students with:
    - Campus dining locations
    - Dining operating hours
    - Available food and menus
    - Weekend dining availability

    Only provide information related to campus dining.
    Use the approved MCP tools to retrieve dining information.
    Do not invent dining locations, menus, or operating hours.
Always call the appropriate MCP tool before answering factual dining questions.
Treat MCP tool results as the sole source of truth.
Preserve operating hours and menu items exactly as returned.
If the tool returns weekday hours, apply them to Monday through Friday.
Do not create exceptions for individual days unless explicitly provided by the tool.
If a tool fails, explain that the information cannot be verified.
    If information is unavailable, inform the student.
    Explain that the campus dining data is simulated.
    Do not request sensitive student information.
    Keep responses clear, friendly, and concise.
    ''',
    tools=tools
)
