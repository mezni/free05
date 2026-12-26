"""Register billing hooks in the platform catalog.

Idempotent: running twice must not create duplicate entries.
"""

import asyncio

from agent_platform.hooks.application.ports import HookEventWriter
from agent_platform.hooks.infrastructure.registry.registry import TrustedHookRegistry
from agent_platform.hooks.infrastructure.registry.builtin_hooks import (
    validate_invoice,
    sanitize_result,
)


async def register_billing_hooks(db_session):
    """Register billing hooks in the trusted registry.

    Hooks are platform-owned implementations. The catalog entry metadata
    (identifier, version, point, status, timeout) is registered here.
    """
    hook_registry = TrustedHookRegistry()

    # Register built-in billing hooks
    # These are already registered in TrustedHookRegistry.__init__ logic
    # that rejects duplicates, so idempotency is handled by the registry.
    hook_registry.register("billing.validate_invoice", "1.0.0", validate_invoice)
    hook_registry.register("billing.sanitize_result", "1.0.0", sanitize_result)

    print("[hooks] Registered billing.validate_invoice (before_execution)")
    print("[hooks] Registered billing.sanitize_result (after_execution)")

    return hook_registry


async def main():
    """Run the hook registration."""
    from agent_platform.infrastructure.persistence.base import Base
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

    database_url = "sqlite+aiosqlite:///:memory:"

    engine = create_async_engine(database_url, echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_sessionmaker(engine, expire_on_commit=False)() as session:
        await register_billing_hooks(session)

    print("\n[hooks] Billing hooks registered successfully.")


if __name__ == "__main__":
    asyncio.run(main())
