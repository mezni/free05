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


def create_agent():
    """
    Trusted runtime entrypoint.

    The actual agent implementation will be added when the
    platform Python runtime contract is implemented.
    """
    raise NotImplementedError("Runtime implementation is not part of MVP1-09")
