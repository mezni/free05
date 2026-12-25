# Billing Agent Example

This is an illustrative example of a billing agent for the Agent Platform. It demonstrates the developer-facing contract and SDK usage, but **is not yet deployable** as a runtime endpoint.

## Overview

The `agent.py` file defines a billing agent using the `AgentBuilder` SDK, specifying:
- Agent name and description
- Runtime entrypoint (`billing_agent:create_agent`)
- AI model configuration (OpenAI provider with configured model reference)
- Required tools (GitHub pull request read/create access)
- Execution hooks (input validation and result auditing)
- Security requirements (execute permission and API key secret reference)

## Agent Definition

The `AgentBuilder.build()` returns an `AgentDefinition` instance. Access the agent properties via the `.agent` attribute:

```python
from agent_platform_sdk import AgentBuilder

billing_agent = (
    AgentBuilder(
        name="billing-assistant",
        description="Assists developers with billing application tasks.",
    )
    ...
    .build()
)

# Access name and description from the AgentDefinition
agent_name = billing_agent.agent.name  # "billing-assistant"
agent_description = billing_agent.agent.description  # "Assists developers with billing application tasks."
```

**Note:** Do not access `billing_agent.name` or `billing_agent.description` directly — use `billing_agent.agent.name` and `billing_agent.agent.description` since the builder returns an `AgentDefinition` wrapper.

## Entrypoint Status

**This example is illustrative only.**

- The `create_agent()` function raises `NotImplementedError("Runtime implementation is not part of MVP1-09")`
- The platform does not import this file during agent registration
- A future runtime packaging and deployment mechanism will make the entrypoint available to the execution worker
- The `examples/` directory shows the developer-facing contract, not a deployable component

## Local Development Environment Variables

For local development, set the following environment variables:

```bash
export AGENT_PLATFORM_URL="http://localhost:8000"
export AGENT_PLATFORM_TOKEN="<OIDC_ACCESS_TOKEN>"
export AGENT_PLATFORM_TENANT_ID="<TENANT_UUID>"
```

**Important:** Never commit a real access token to the repository or store it in the agent definition. The `AGENT_PLATFORM_TOKEN` should be an OIDC access token obtained from your identity provider. Consider using a secrets manager or `.env` file (gitignored) for local development.

## SDK Contract

```python
from agent_platform_sdk import AgentBuilder

billing_agent = (
    AgentBuilder(
        name="billing-assistant",
        description="Assists developers with billing application tasks.",
    )
    .runtime("billing_agent:create_agent")
    .model(
        provider="openai",
        model="configured-model-reference",
        temperature=0,
    )
    .require_tool("github.pull_request.read")
    .require_tool("github.pull_request.create")
    .hooks(
        before_execution=("billing.validate_input",),
        after_execution=("billing.audit_result",),
    )
    .security(
        required_permissions=("agent.execute",),
        secret_references=("billing-agent-api-key",),
    )
    .build()
)
```

## Next Steps

When the platform Python runtime contract is implemented, the `create_agent()` function should be replaced with the actual agent implementation that performs billing-related tasks for developers.

## Related Files

- `agent.py` - The agent definition using AgentBuilder SDK
- `pyproject.toml` - Placeholder package configuration (to be populated when deployable)