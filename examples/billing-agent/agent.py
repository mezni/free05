from agent_platform_sdk import AgentBuilder


def create_agent():
    return (
        AgentBuilder(
            name="Billing Assistant",
            description="Reviews billing changes and prepares pull requests.",
        )
        .runtime(
            language="python",
            entrypoint="billing_agent:execute",
        )
        .require_tool("github.pull_request.read")
        .require_tool("github.pull_request.create")
        .build()
    )


if __name__ == "__main__":
    agent = create_agent()
    print(agent.model_dump_json(indent=2))
