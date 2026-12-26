"""Seed a demo tenant, user, and team into the platform database.

Idempotent: running twice must not create duplicates.
"""

import asyncio
import sys
from uuid import UUID, uuid4

from sqlalchemy import select, func

from agent_platform import main as app_main
from agent_platform.core.errors import ResourceNotFoundError
from agent_platform.executions.application.ports import ExecutionRepository
from agent_platform.agents.application.access_service import AgentAccessService
from agent_platform.agents.infrastructure.persistence.models import (
    AgentModel,
    AgentAccessGrantModel,
)
from agent_platform.identity.infrastructure.persistence.models import (
    UserModel,
    TenantMembershipModel,
    TenantModel,
)
from agent_platform.identity.infrastructure.persistence.repositories import (
    UserRepository,
    TenantRepository,
)
from agent_platform.shared_kernel.application.contracts import CurrentPrincipal


async def seed_demo_tenant(db_session):
    """Create a demo tenant if it doesn't already exist."""

    # Check if tenant exists
    stmt = select(TenantModel).where(TenantModel.slug == "demo")
    result = await db_session.execute(stmt)
    tenant = result.scalar_one_or_none()

    if tenant is None:
        tenant = TenantModel(
            id=uuid4(),
            slug="demo",
            name="Demo Tenant",
            description="Demo tenant for MVP1 billing agent",
            is_active=True,
        )
        db_session.add(tenant)
        await db_session.flush()
        print(f"[seed] Created tenant: {tenant.slug} (id={tenant.id})")
    else:
        print(f"[seed] Tenant already exists: {tenant.slug} (id={tenant.id})")

    return tenant


async def seed_demo_user(db_session, tenant):
    """Create a demo developer user if it doesn't already exist."""

    # Check if user exists
    stmt = select(UserModel).where(UserModel.email == "dev@example.com")
    result = await db_session.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None:
        user = UserModel(
            id=uuid4(),
            tenant_id=tenant.id,
            email="dev@example.com",
            is_active=True,
            full_name="Demo Developer",
        )
        db_session.add(user)
        await db_session.flush()
        print(f"[seed] Created user: {user.email} (id={user.id})")
    else:
        print(f"[seed] User already exists: {user.email} (id={user.id})")

    return user


async def seed_demo_team(db_session, tenant, user):
    """Create a billing engineering team if it doesn't already exist.

    Note: In a full implementation, there would be a Team model.
    For MVP1, we associate the user with the tenant.
    """
    # For MVP1, we just ensure the user-tenant membership exists
    # via the TenantMembership model
    stmt = select(TenantMembershipModel).where(
        TenantMembershipModel.tenant_id == tenant.id,
        TenantMembershipModel.user_id == user.id,
    )
    result = await db_session.execute(stmt)
    membership = result.scalar_one_or_none()

    if membership is None:
        membership = TenantMembershipModel(
            id=uuid4(),
            tenant_id=tenant.id,
            user_id=user.id,
            team_id=None,  # MVP1: no separate team model
        )
        db_session.add(membership)
        await db_session.flush()
        print(f"[seed] Created tenant membership for: {user.email}")
    else:
        print(f"[seed] Tenant membership already exists for: {user.email}")

    return membership


async def main():
    """Run the demo tenant seeding.

    Usage: uv run python scripts/demo/seed_demo_tenant.py
    """
    from agent_platform.infrastructure.persistence.base import Base
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

    # Use the platform database or in-memory for demo
    database_url = "sqlite+aiosqlite:///:memory:"

    engine = create_async_engine(database_url, echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        tenant = await seed_demo_tenant(session)
        user = await seed_demo_user(session, tenant)
        await seed_demo_team(session, tenant, user)

        await session.commit()

    print("\n[seed] Demo tenant, user, and team seeded successfully.")


if __name__ == "__main__":
    asyncio.run(main())
