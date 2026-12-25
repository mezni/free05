import asyncio
import os
from uuid import UUID

from agent_platform_sdk import (
    AgentPlatformClient,
    AgentPlatformConfig,
    StaticTokenProvider,
)

from agent import billing_agent


async def main() -> None:
    token = os.environ["AGENT_PLATFORM_TOKEN"]
    tenant_id = UUID(os.environ["AGENT_PLATFORM_TENANT_ID"])

    config = AgentPlatformConfig(
        base_url=os.getenv(
            "AGENT_PLATFORM_URL",
            "http://localhost:8000",
        ),
        tenant_id=tenant_id,
    )

    async with AgentPlatformClient(
        config,
        StaticTokenProvider(token),
    ) as client:
        agent = await client.agents.register(
            name=billing_agent.agent.name,
            description=billing_agent.agent.description,
        )

        version = await client.agents.create_version(
            agent_id=UUID(agent["id"]),
            version="1.0.0",
            definition=billing_agent,
        )

        published = await client.agents.publish(
            agent_id=UUID(agent["id"]),
            version_id=UUID(version["id"]),
        )

        print("Agent:", agent["id"])
        print("Version:", version["id"])
        print("Publication:", published)


if __name__ == "__main__":
    asyncio.run(main())
