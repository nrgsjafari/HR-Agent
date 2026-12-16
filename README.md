# HR Agent

An experimental HR assistant built using the Tool Calling Agent
pattern and Model Context Protocol (MCP).

## Project Status

Phase 01 - Project architecture and local scaffolding.

The Python modules currently contain responsibility descriptions.
Runtime functionality has not been implemented yet.

## Objectives

- Explore LLM tool calling.
- Integrate OpenCode with a local MCP server.
- Implement deterministic security guardrails.
- Evaluate HR Agent behavior.
- Improve reliability and safety.

## Technology Stack

- Python 3.12
- OpenCode
- Official MCP Python SDK (FastMCP)
- Pydantic
- pytest
- JSON and Markdown

## Architecture

```text
User
  |
OpenCode <--> LLM
  |
MCP (stdio)
  |
Python MCP Server
  |
Guardrails
  |
HR Tools
  |
Services and Data
```

## Project Structure

| Directory | Responsibility |
|---|---|
| src/tools/ | MCP tool definitions |
| src/guardrails/ | Security and safety controls |
| src/services/ | HR business logic |
| src/utils/ | Shared utilities |
| data/ | Policies and fixed data |
| evaluation/ | Evaluation scenarios and metrics |
| tests/ | Automated tests |
| results/ | Local evaluation outputs |
| docs/ | Project documentation |

## Planned Tools

- search_policies
- get_calendar
- get_leave_balance
- submit_leave_request
- calculator

## Security Principles

- Enforce authorization in Python.
- Validate tool arguments.
- Require trusted confirmation for sensitive operations.
- Prevent duplicate submissions.
- Treat retrieved documents as untrusted content.
- Keep credentials outside version control.

## Development Workflow

1. Create a feature branch.
2. Implement the assigned changes.
3. Run relevant tests.
4. Commit and push the changes.
5. Open a pull request.

## Installation

Installation instructions will be added after dependency
compatibility has been verified.