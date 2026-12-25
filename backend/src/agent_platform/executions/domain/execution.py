from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from agent_platform.executions.domain.enums import (
    ExecutionStatus,
    TERMINAL_STATUSES,
)
from agent_platform.executions.domain.errors import (
    InvalidExecutionTransitionError,
)


@dataclass(slots=True)
class Execution:
    id: UUID
    trace_id: UUID
    tenant_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    requested_by: UUID
    input_payload: dict
    status: ExecutionStatus
    created_at: datetime
    started_at: datetime | None = None
    completed_at: datetime | None = None
    error_code: str | None = None

    @classmethod
    def queue(
        cls,
        *,
        execution_id: UUID,
        trace_id: UUID,
        tenant_id: UUID,
        agent_id: UUID,
        agent_version_id: UUID,
        requested_by: UUID,
        input_payload: dict,
    ) -> "Execution":
        return cls(
            id=execution_id,
            trace_id=trace_id,
            tenant_id=tenant_id,
            agent_id=agent_id,
            agent_version_id=agent_version_id,
            requested_by=requested_by,
            input_payload=input_payload,
            status=ExecutionStatus.QUEUED,
            created_at=datetime.now(UTC),
        )

    def start(self) -> None:
        if self.status != ExecutionStatus.QUEUED:
            raise InvalidExecutionTransitionError()
        self.status = ExecutionStatus.RUNNING
        self.started_at = datetime.now(UTC)

    def complete(self, status: ExecutionStatus) -> None:
        if self.status != ExecutionStatus.RUNNING:
            raise InvalidExecutionTransitionError()
        if status not in TERMINAL_STATUSES:
            raise InvalidExecutionTransitionError()
        self.status = status
        self.completed_at = datetime.now(UTC)
