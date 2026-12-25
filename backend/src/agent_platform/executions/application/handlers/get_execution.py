from uuid import UUID

from agent_platform.core.errors import ResourceNotFoundError
from agent_platform.executions.application.ports import ExecutionRepository
from agent_platform.executions.domain.execution import Execution


class GetExecutionHandler:
    def __init__(self, execution_repo: ExecutionRepository) -> None:
        self._execution_repo = execution_repo

    async def handle(self, execution_id: UUID, principal) -> Execution:
        execution = await self._execution_repo.get(execution_id)
        if execution is None:
            raise ResourceNotFoundError("Execution not found")

        # Tenant isolation: verify the execution belongs to the caller's tenant
        if execution.tenant_id != principal.tenant_id:
            raise ResourceNotFoundError("Execution not found")

        return execution
