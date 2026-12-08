# INFO 520 – Campus Support System

## Project Overview

The Campus Support System is a multi-agent AI application
deployed on Google Cloud Platform (GCP). It provides a
centralized interface for answering campus-related questions
about dining, parking, and facilities.

All campus information is simulated for educational purposes
and does not represent official VCU information.

## System Architecture

The system consists of six Cloud Run services:

| Service | Responsibility |
|---|---|
| campus-coordinator | Routes requests and combines responses |
| campus-dining-agent | Answers dining questions |
| campus-parking-agent | Answers parking questions |
| campus-facilities-agent | Answers facilities questions |
| campus-dining-mcp | Provides dining data |
| campus-services-mcp | Provides parking and facilities data |

![System Architecture](Info520_architecture_diagram.png)

## Technologies

- Google Cloud Run
- Google Agent Development Kit (ADK)
- Gemini 3.5 Flash
- Agent-to-Agent Protocol (A2A)
- Model Context Protocol (MCP)
- JSON-RPC
- Server-Sent Events (SSE)
- Google Cloud IAM
- Cloud Logging and Cloud Trace
- Python and GitHub

## Communication Flow

1. The user submits a question to the Coordinator.
2. The Coordinator identifies the appropriate specialists.
3. Specialists receive requests through A2A.
4. Specialists retrieve information through MCP tools.
5. The Coordinator combines the specialist responses.
6. The final response is returned to the user.
### Message Flow Diagram

The following sequence diagram illustrates how a dining request travels through the Coordinator Agent, Dining Agent, and Dining MCP server.

![Message Flow Diagram](INFO520_message_flow_diagram.png)
The system also supports streaming responses through SSE.

## Dining MCP Tools

| Tool | Purpose |
|---|---|
| get_dining_locations | Retrieves available dining locations |
| get_dining_hours | Retrieves operating hours |
| get_menu | Retrieves menu information |

## Security

The system uses HTTPS, Google Cloud IAM, service accounts,
and authenticated service-to-service communication.

Security testing confirmed that:

- All three specialist agents rejected unauthenticated requests.
- The Coordinator refused a request for private student data.
- No actual student records are used in the simulated datasets.

## Performance Evaluation

Twenty baseline requests were conducted across dining,
parking, facilities, and combined campus use cases.

| Metric | Result |
|---|---:|
| Baseline test requests | 20 |
| Successful HTTP responses | 20 |
| HTTP success rate | 100% |
| Preliminary satisfactory response rate | 90% |
| Average end-to-end latency | 37.94 seconds |
| A2A HTTP exchanges | 25 |
| MCP HTTP exchanges | 171 |
| Total internal HTTP exchanges | 196 |

The preliminary response-quality score is not a fully
verified factual accuracy rate.

### Service Latency

The following measurements include successful HTTP 200
POST requests from the baseline logs.

| Service | Average (s) | Maximum (s) |
|---|---:|---:|
| Coordinator | 38.150 | 137.566 |
| Dining Agent | 21.583 | 134.412 |
| Parking Agent | 8.525 | 16.103 |
| Facilities Agent | 37.715 | 76.187 |
| Dining MCP | 0.362 | 5.495 |
| Campus Services MCP | 0.046 | 4.141 |

## Failure Testing

| Scenario | Observed Result |
|---|---|
| Invalid JSON-RPC method | Error -32601: Method not found |
| Invalid MCP tool | Unknown tool; isError: true |
| Client-side timeout | curl error 28 after 1.002 seconds |
| Post-failure verification | Valid dining request completed |
| Unauthorized access | HTTP 403 Forbidden |
| Private-data request | Coordinator refused the request |

Normal Dining Agent operation was verified following the
controlled failure tests.

## Streaming Verification

A combined request involving parking, dining, and facilities
successfully produced incremental SSE events and a complete
final response.

All three specialists returned information that the
Coordinator combined into a single answer.

## System Improvements

Baseline testing identified an incorrect Friday closing time
for Snead Hall Cafe.

The Dining Agent instructions were updated to prioritize MCP
source data and avoid inventing operating-hour exceptions.
Authentication handling was also improved.

Subsequent targeted tests returned the correct weekday
hours of 8 AM to 5 PM.

## Example Requests

- What are the operating hours for Snead Hall Cafe?
- Where can visitors park on campus?
- Where can I find a computer lab?
- I am visiting campus Friday. Where can I park, get lunch,
  and find a place to study?

## Google Cloud Deployment

- Project: info-520-capstone-project-jsnk
- Region: us-central1
- Hosting: Google Cloud Run

Access requires appropriate Google Cloud IAM permissions.

## Known Limitations

- Campus information is simulated.
- AI-generated responses may contain inaccuracies.
- Model availability and rate limits may affect performance.
- Full post-improvement accuracy testing remains outstanding.
- HTTP exchanges are measured rather than individual
  logical protocol messages.
- End-to-end distributed trace correlation remains unverified.
- Client-side timeout testing does not establish automatic
  Coordinator recovery from a slow specialist.
- The shared Campus Services MCP service account requires
  further least-privilege review.

## Team Contributions

### Jaelei Spears
- Dining Agent and Dining MCP development
- Cloud Run deployment and authentication
- Performance, security, and failure testing
- Dining response accuracy improvements
- Technical documentation

### Nana
- Coordinator Agent development
- Parking and Facilities Agent development
- Shared Campus Services MCP
- Multi-agent integration and orchestration

## Disclaimer

This application was developed for the INFO 520 capstone
project and is intended for educational demonstration only.
## Generative AI Usage

Generative AI, including ChatGPT, was used as a development and learning resource throughout this project. AI assistance supported the following activities:

- Understanding multi-agent architecture and the implementation of A2A and MCP protocols.
- Providing step-by-step guidance for configuring and deploying services on Google Cloud Platform.
- Generating and refining portions of Python code, configuration files and Cloud Shell commands.
- Troubleshooting authentication, IAM permissions, service connectivity and deployment errors.
- Developing testing procedures and interpreting performance measurements and Cloud Logging results.

AI-generated suggestions and code were reviewed, adapted, implemented and tested by team members. The team was responsible for architectural decisions, deployment, system integration, validation and final deliverables.
