"""Worker bootstrap: assemble dependencies and create a :class:`WorkerRunner`.

This module is dedicated to composition; it does not contain domain logic
or repository implementations."""

import asyncio
import logging

from agent_platform.infrastructure.persistence.unit_of_work import SqlAlchemyUnitOfWork
from agent_platform.executions.application.handlers.process_execution import (
    ProcessExecutionHandler,
)
from agent_platform.executions.application.ports import (
    ExecutionRepository,
    OutboxRepository,
    ExecutionUnitOfWork as UoWProtocol,
)
from agent_platform.executions.infrastructure.persistence.repositories import (
    ExecutionRepository as ExecutionRepoImpl,
    OutboxRepository as OutboxRepoImpl,
)
from agent_platform.executions.infrastructure.persistence.models import (
    ExecutionModel,
    OutboxMessageModel,
    Base,
)
from agent_platform.executions.application.trace_writer import TraceWriter
from agent_platform.runtime.application.runtime_service import RuntimeService
from agent_platform.runtime.infrastructure.python.adapter import PythonRuntimeAdapter
from agent_platform.runtime.infrastructure.python.registry import (
    TrustedAgentRegistry,
    AgentRegistration,
)
from agent_platform.worker.config import WorkerSettings
from agent_platform.worker.runner import WorkerRunner
from agent_platform.hooks.infrastructure.registry.registry import TrustedHookRegistry
from agent_platform.hooks.infrastructure.registry.builtin_hooks import (
    validate_invoice,
    sanitize_result,
)
from agent_platform.tools.infrastructure.adapters.registry import ToolAdapterRegistry
from agent_platform.tools.application.services.tool_gateway import ToolGateway


async def build_worker() -> WorkerRunner:
    """Construct a fully configured :class:`WorkerRunner`."""
    # 1. Read settings.
    settings = WorkerSettings()

    # 2. Database engine and session factory.
    # In production this would read from a DSN / URL config.
    database_url = "sqlite+aiosqlite:///:memory:"  # placeholder
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

    engine = create_async_engine(database_url, echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    # 3. Ensure tables exist (models are already registered via Base.metadata).
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # 4. Repository instances (injected via the unit of work).
    execution_repo = ExecutionRepoImpl(session_factory)
    outbox_repo = OutboxRepoImpl(session_factory)

    # 5. Definition repository (trusted agent registry).
    definition_repo = TrustedAgentRegistry()

    # 6. Register trusted platform-owned agents.
    from agent_platform.builtin_agents.billing.invoice_review import (
        execute_invoice_review,
    )

    definition_repo.register(
        "billing.invoice-review.v1",
        execute_invoice_review,
    )

    # 7. Trusted hook registry.
    hook_registry = TrustedHookRegistry()

    # 8. Register built-in platform hooks.
    hook_registry.register(
        "billing.validate_invoice",
        "1.0.0",
        validate_invoice,
    )
    hook_registry.register(
        "billing.sanitize_result",
        "1.0.0",
        sanitize_result,
    )

    # 9. Runtime adapter (platform-controlled implementation).
    runtime_adapter = PythonRuntimeAdapter(
        registry=definition_repo,
        implementation_resolver=lambda request: "billing.invoice-review.v1",
        timeout_seconds=settings.execution_timeout_seconds,
    )

    # 10. Runtime service.
    runtime_service = RuntimeService(adapter=runtime_adapter)

    # 11. Trace / event writer.
    # The trace writer needs a unit-of-work factory that yields a session.
    async def uow_factory():
        async with session_factory() as session:
            yield session

    trace_writer = TraceWriter()

    # 12. Process execution handler.
    processor = ProcessExecutionHandler(
        unit_of_work_factory=uow_factory,
        runtime_service=runtime_service,
        trace_writer=trace_writer,
        definition_repository=definition_repo,
    )

    # 13. Worker runner.
    runner = WorkerRunner(
        outbox_repo=outbox_repo,
        processor=processor,
        poll_interval_seconds=settings.poll_interval_seconds,
        worker_lease_seconds=settings.outbox_lease_seconds,
        execution_lease_seconds=settings.execution_lease_seconds,
        max_attempts=settings.max_attempts,
        execution_timeout_seconds=settings.execution_timeout_seconds,
    )

    return runner
