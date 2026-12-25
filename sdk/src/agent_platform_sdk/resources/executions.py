from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from agent_platform_sdk.transport.http import HttpTransport


class ExecutionResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    execution_id: UUID
    trace_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    status: str


class ExecutionResource:
    def __init__(self, transport: HttpTransport) -> None:
        self._transport = transport

    async def invoke(
        self,
        *,
        agent_id: UUID,
        version_id: UUID,
        input: dict[str, Any],
        idempotency_key: str | None = None,
    ) -> ExecutionResponse:
        headers: dict[str, str] | None = (None,)

        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key

        result = await self._transport.request(
            "POST",
            f"/api/v1/agents/{agent_id}/executions",
            json={
                "version_id": str(version_id),
                "input": input,
            },
            # Add headers support to HttpTransport before using this method.
        )
        return ExecutionResponse.model_validate(result)
