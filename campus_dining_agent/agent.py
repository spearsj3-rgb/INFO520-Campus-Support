import os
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
                url=mcp_url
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
    If information is unavailable, inform the student.
    Explain that the campus dining data is simulated.
    Do not request sensitive student information.
    Keep responses clear, friendly, and concise.
    ''',
    tools=tools
)
