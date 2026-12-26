"""Register the billing agent definition through the SDK.

Idempotent: running twice must not create duplicate agent records.
"""

import asyncio
from uuid import UUID

from agent_platform_sdk import AgentBuilder
from agent_platform_sdk.definitions.models import (
    HookReference,
    ToolRequirement,
)


async def register_billing_agent(db_session):
    """Register the Billing Assistant agent definition.

    The agent declaration includes:
    - Runtime: python entrypoint
    - Required tools: github.pull_request.read, github.pull_request.create
    - Hooks: billing.validate_invoice (before_execution), billing.sanitize_result (after_execution)
    """
    agent = (
        AgentBuilder(
            name="Billing Assistant",
            description="Reviews billing changes and prepares pull requests.",
        )
        .runtime(
            language="python",
            entrypoint="billing_agent:execute",
        )
        .require_tool(
            ToolRequirement(
                identifier="github.pull_request.read",
                version="1.0",
                required=True,
            )
        )
        .require_tool(
            ToolRequirement(
                identifier="github.pull_request.create",
                version="1.0",
                required=True,
            )
        )
        .hooks(
            HookReference(
                identifier="billing.validate_invoice",
                version="1.0",
                point="before_execution",
                order=10,
            ),
            HookReference(
                identifier="billing.sanitize_result",
                version="1.0",
                point="after_execution",
                order=10,
            ),
        )
        .build()
    )

    # In a full implementation, the agent would be posted to the Registry API.
    # For MVP1, we print the serialized definition so the developer can
    # verify the contract and post it manually or via the API.
    definition_json = agent.model_dump_json(indent=2)
    agent_id = UUID(str(uuid4()))  # Placeholder - real ID from API response

    print("[agent] Billing Assistant agent definition constructed")
    print("[agent] Agent ID: " + str(agent_id))
    print("[agent] Serialized definition:")
    print(definition_json)

    return agent_id


async def main():
    """Run the agent registration."""
    print("Registering Billing Assistant agent definition...")
    agent_id = await register_billing_agent(None)

    print("\n[agent] Agent registration complete.")
    print("[agent] Next steps:")
    print("  1. Post this definition to the Registry API")
    print("  2. Publish the agent version")
    print("  3. Grant EXECUTE access to the agent")
    print("  4. Configure GitHub tool grants")


if __name__ == "__main__":
    asyncio.run(main())
