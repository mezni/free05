import asyncio
import json
import os

from agent_platform_sdk import AgentPlatformClient
from agent_platform_sdk.auth import StaticTokenProvider
from agent_platform_sdk.config import AgentPlatformConfig


async def main() -> None:
    token = os.environ["AGENT_PLATFORM_TOKEN"]
    tenant_id = os.environ["AGENT_PLATFORM_TENANT_ID"]
    agent_id = os.environ["AGENT_PLATFORM_AGENT_ID"]
    version_id = os.environ["AGENT_PLATFORM_VERSION_ID"]

    async with AgentPlatformClient(
        config=AgentPlatformConfig(
            base_url=os.getenv(
                "AGENT_PLATFORM_URL",
                "http://localhost:8000",
            ),
            tenant_id=tenant_id,
        ),
        token_provider=StaticTokenProvider(token),
    ) as client:
        execution = await client.executions.submit(
            agent_id=agent_id,
            version_id=version_id,
            input={"task": "Review the billing change and prepare a pull request."},
        )

        print(
            json.dumps(
                {
                    "execution_id": str(execution.execution_id),
                    "trace_id": str(execution.trace_id),
                    "status": execution.status,
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    asyncio.run(main())
