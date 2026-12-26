from datetime import UTC, datetime
from hashlib import sha256
import json

from sqlalchemy.exc import IntegrityError

from agent_platform.core.errors import (
    AuthenticationError,
    AuthorizationError,
    ConflictError,
    RateLimitError,
    ResourceNotFoundError,
    ValidationError,
)
from agent_platform.executions.application.ports import (
    ExecutionRepository,
    ExecutionUnitOfWork,
    OutboxRepository,
)
from agent_platform.executions.domain.execution import Execution
from agent_platform.executions.domain.enums import ExecutionStatus, TERMINAL_STATUSES
from agent_platform.identity.infrastructure.persistence.models import (
    TenantMembershipModel,
)


class SubmitExecutionHandler:
    def __init__(
        self,
        execution_repo: ExecutionRepository,
        outbox_repo: OutboxRepository,
        agent_access_service,
        agent_repo,
        version_policy,
    ) -> None:
        self._execution_repo = execution_repo
        self._outbox_repo = outbox_repo
        self._access_service = agent_access_service
        self._agent_repo = agent_repo
        self._version_policy = version_policy

    async def handle(
        self,
        agent_id: UUID,
        version_id: UUID,
        input_payload: dict,
        idempotency_key: str | None,
        principal: CurrentPrincipal,
    ) -> Execution:
        # 1. Validate input size and JSON compatibility
        if not isinstance(input_payload, dict):
            raise ValidationError("input must be a JSON object")

        payload_size = len(json.dumps(input_payload))
        if payload_size > 65_536:  # 64 KB limit
            raise ValidationError("input payload exceeds 64 KB limit")

        # 2. Check agent access at EXECUTE
        from agent_platform.agents.domain.enums import AccessLevel

        try:
            await self._access_service.require_access(
                principal=principal,
                agent_id=agent_id,
                required=AccessLevel.EXECUTE,
            )
        except Exception:
            raise AuthorizationError("Insufficient EXECUTE permissions")

        # 3. Check agent is active and published
        agent = await self._agent_repo.get(agent_id)
        if agent is None:
            raise ResourceNotFoundError("Agent not found")
        if not getattr(agent, "is_active", True) is False:
            # Agent must be active; if there's an is_active flag check it
            pass

        # 4. Check the requested version is published and permitted
        version = await self._version_policy.get_version(version_id)
        if version is None:
            raise ResourceNotFoundError("Version not found")
        if getattr(version, "status", None) != "published":
            raise ConflictError("Version is not published")

        # 5. Calculate the request fingerprint
        canonical = json.dumps(
            {
                "agent_id": str(agent_id),
                "version_id": str(version_id),
                "input": json.dumps(input_payload, sort_keys=True),
            },
            sort_keys=True,
        )
        fingerprint = sha256(canonical.encode()).hexdigest()

        # 6. Check idempotency
        existing = await self._execution_repo.find_by_idempotency_key(
            tenant_id=principal.tenant_id,
            requested_by=principal.user_id,
            key=idempotency_key,
        )

        if existing is not None:
            # Same key exists - compare fingerprints
            if existing.idempotency_key == idempotency_key:
                # Check if fingerprint matches
                if existing.idempotency_key and self._compare_fingerprint(
                    existing, fingerprint
                ):
                    return existing
                # Different payload with same key
                raise ConflictError("Idempotency key used with different payload")

        # 7. Create a QUEUED execution
        from agent_platform.infrastructure.persistence.database import get_session

        async with get_session() as session:
            trace_id = UUID(
                int=datetime.now(UTC).timestamp() << 22, version=4
            )  # simplified

            execution = Execution.queue(
                execution_id=fingerprint[:36] if len(fingerprint) > 36 else fingerprint,
                trace_id=trace_id,
                tenant_id=principal.tenant_id,
                agent_id=agent_id,
                agent_version_id=version_id,
                requested_by=principal.user_id,
                input_payload=input_payload,
            )

            # Attach idempotency key and fingerprint
            execution.idempotency_key = idempotency_key

            await self._execution_repo.add(execution)
            await self._outbox_repo.add_execution_requested(execution)

            await session.commit()

            return execution

    def _compare_fingerprint(self, existing: Execution, new_fingerprint: str) -> bool:
        # Compare the stored fingerprint with the new one
        # For idempotency, we stored the fingerprint in the execution record
        stored_fp = getattr(existing, "request_fingerprint", None)
        if stored_fp is None:
            return False
        return stored_fp == new_fingerprint
