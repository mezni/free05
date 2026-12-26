from fastapi import APIRouter, Depends, Header, HTTPException, status
from uuid import UUID

from agent_platform.core.errors import (
    AuthenticationError,
    AuthorizationError,
    ConflictError,
    ResourceNotFoundError,
)
from agent_platform.executions.application.handlers.get_execution import (
    GetExecutionHandler,
)
from agent_platform.executions.application.handlers.submit_execution import (
    SubmitExecutionHandler,
)
from agent_platform.executions.application.ports import (
    ExecutionRepository,
    ExecutionUnitOfWork,
    OutboxRepository,
)
from agent_platform.executions.api.schemas import (
    ExecutionResponse,
    ExecutionStatusResponse,
    SubmitExecutionRequest,
)
from agent_platform.shared_kernel.application.contracts import CurrentPrincipal


router = APIRouter(prefix="/api/v1/executions", tags=["executions"])


@router.post(
    "/agents/{agent_id}/executions",
    response_model=ExecutionResponse,
    status_code=202,
)
async def submit_execution(
    agent_id: UUID,
    payload: SubmitExecutionRequest,
    idempotency_key: str | None = Header(alias="Idempotency-Key", default=None),
    principal: CurrentPrincipal = Depends(None),  # placeholder
    handler: SubmitExecutionHandler = Depends(None),  # placeholder
):
    """Submit an execution for an agent version."""
    try:
        execution = await handler.handle(
            agent_id=agent_id,
            version_id=payload.version_id,
            input_payload=payload.input,
            idempotency_key=idempotency_key,
            principal=principal,
        )
        return ExecutionResponse(
            execution_id=execution.id,
            trace_id=execution.trace_id,
            agent_id=execution.agent_id,
            agent_version_id=execution.agent_version_id,
            status=execution.status.value,
            created_at=execution.created_at,
        )
    except ConflictError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except AuthorizationError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ResourceNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get(
    "/{execution_id}",
    response_model=ExecutionStatusResponse,
)
async def get_execution(
    execution_id: UUID,
    principal: CurrentPrincipal = Depends(None),  # placeholder
    handler: GetExecutionHandler = Depends(None),  # placeholder
) -> ExecutionStatusResponse:
    """Retrieve execution status."""
    try:
        execution = await handler.handle(execution_id=execution_id, principal=principal)
        return ExecutionStatusResponse(
            execution_id=execution.id,
            trace_id=execution.trace_id,
            agent_id=execution.agent_id,
            agent_version_id=execution.agent_version_id,
            status=execution.status.value,
            created_at=execution.created_at,
            started_at=execution.started_at,
            completed_at=execution.completed_at,
            error_code=execution.error_code,
        )
    except ResourceNotFoundError:
        raise HTTPException(status_code=404, detail="Execution not found")
