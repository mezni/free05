from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.executions.domain.execution import Execution
from agent_platform.executions.domain.errors import InvalidExecutionTransitionError
from agent_platform.infrastructure.persistence.models.execution import ExecutionModel
from agent_platform.infrastructure.persistence.models.outbox import OutboxMessageModel


class ExecutionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, execution_id: UUID) -> Execution | None:
        result = await self._session.get(ExecutionModel, execution_id)
        if result is None:
            return None
        return self._to_domain(result)

    async def find_by_idempotency_key(
        self,
        tenant_id: UUID,
        requested_by: UUID,
        key: str,
    ) -> Execution | None:
        stmt = (
            select(ExecutionModel)
            .where(ExecutionModel.tenant_id == tenant_id)
            .where(ExecutionModel.requested_by == requested_by)
            .where(ExecutionModel.idempotency_key == key)
        )
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        if row is None:
            return None
        return self._to_domain(row)

    async def add(self, execution: Execution) -> None:
        model = self._to_model(execution)
        self._session.add(model)

    def _to_domain(self, model: ExecutionModel) -> Execution:
        return Execution(
            id=model.id,
            trace_id=model.trace_id,
            tenant_id=model.tenant_id,
            agent_id=model.agent_id,
            agent_version_id=model.agent_version_id,
            requested_by=model.requested_by,
            input_payload=model.input_payload,
            status=model.status,
            created_at=model.created_at,
            started_at=model.started_at,
            completed_at=model.completed_at,
            error_code=model.error_code,
        )

    def _to_model(self, execution: Execution) -> ExecutionModel:
        from datetime import UTC, datetime

        return ExecutionModel(
            id=execution.id,
            tenant_id=execution.tenant_id,
            agent_id=execution.agent_id,
            agent_version_id=execution.agent_version_id,
            requested_by=execution.requested_by,
            trace_id=execution.trace_id,
            status=execution.status.value,
            input_payload=execution.input_payload,
            created_at=execution.created_at,
            started_at=execution.started_at,
            completed_at=execution.completed_at,
            error_code=execution.error_code,
            idempotency_key=getattr(execution, "idempotency_key", None),
        )
