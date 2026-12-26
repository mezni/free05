# Billing Agent Example

This example demonstrates a declarative agent definition using the Agent Platform SDK.

## Agent Definition

The agent is defined in `agent.py` using the `AgentBuilder` API:

- **Name**: Billing Assistant
- **Description**: Reviews billing changes and prepares pull requests.
- **Runtime**: Python with entrypoint `billing_agent:execute`
- **Required tools**: `github.pull_request.read`, `github.pull_request.create`

The agent definition is declarative - it declares requirements (tools, hooks) but does not grant access or deploy code. The platform resolves these to trusted, installed implementations.

## Running the Agent

```bash
# Set required environment variables
export AGENT_PLATFORM_URL="http://localhost:8000"
export AGENT_PLATFORM_TENANT_ID="<tenant-uuid>"
export AGENT_PLATFORM_AGENT_ID="<agent-uuid>"
export AGENT_PLATFORM_VERSION_ID="<published-version-uuid>"
export AGENT_PLATFORM_TOKEN="<short-lived-token>"

# Run the agent
uv run python run.py
```

The SDK submits an execution to the platform and prints the execution ID, trace ID, and status.

## Notes

- The agent definition does not grant GitHub access or deploy the Python entrypoint.
- The platform must resolve the entrypoint to a trusted, installed implementation.
- See the SDK documentation for the exact `AgentBuilder` and `HookReference` signatures.