"""Shared MCP connection configuration for Parking and Facilities ADK agents.

Cloud Shell development may use a loopback HTTP endpoint. For Cloud Run, set
CAMPUS_MCP_URL to the private HTTPS MCP URL. On Cloud Run, service account
ADC supplies short-lived ID tokens; do not store tokens in source or .env.
"""
import os
import asyncio
import httpx
from urllib.parse import urlsplit
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams


def _authorization(tool_context=None) -> dict[str, str]:
    endpoint = os.environ["CAMPUS_MCP_URL"]
    if endpoint.startswith("http://127.0.0.1:") or endpoint.startswith("http://localhost:"):
        return {}  # Local development only; NOT suitable for the graded TLS deployment.
    if not endpoint.startswith("https://"):
        raise ValueError("Remote CAMPUS_MCP_URL must use HTTPS")
    # Short-lived token supplied only for a temporary Cloud Shell test, if used.
    temporary = os.environ.get("CAMPUS_MCP_ID_TOKEN")
    if temporary:
        return {"Authorization": f"Bearer {temporary}"}
    from google.auth.transport.requests import Request
    from google.oauth2 import id_token
    # Cloud Run IAM audience is the service base URL, not the /mcp endpoint.
    parts = urlsplit(endpoint)
    audience = os.environ.get("CAMPUS_MCP_AUDIENCE", f"{parts.scheme}://{parts.netloc}")
    token = id_token.fetch_id_token(Request(), audience)
    return {"Authorization": f"Bearer {token}"}



async def _attach_auth(request):
    headers = await asyncio.to_thread(_authorization)
    request.headers.update(headers)


def _authenticated_client(headers=None, timeout=None, auth=None, **kwargs):
    return httpx.AsyncClient(
        headers=headers,
        timeout=timeout,
        auth=auth,
        event_hooks={"request": [_attach_auth]},
        **kwargs
    )


def toolset(allowed_tools: list[str]) -> McpToolset:
    endpoint = os.environ["CAMPUS_MCP_URL"]

    return McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=endpoint,
            timeout=30.0,
            httpx_client_factory=_authenticated_client,
        ),
        tool_filter=allowed_tools,
    )
