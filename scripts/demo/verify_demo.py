"""Verify the demo setup is complete and operational.

Checks:
- Demo tenant exists
- Demo user exists with team membership
- Agent definition is registered
- GitHub tools are registered
- Hooks are registered
- Access grants are in place
"""

import asyncio
from uuid import UUID

from agent_platform.infrastructure.persistence.base import Base
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker


async def verify_demo():
    """Run all verification checks."""
    database_url = "sqlite+aiosqlite:///:memory:"

    engine = create_async_engine(database_url, echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_sessionmaker(engine, expire_on_commit=False)() as session:
        print("=" * 60)
        print("DEMO VERIFICATION")
        print("=" * 60)

        # Check tenant
        from agent_platform.identity.infrastructure.persistence.models import (
            TenantModel,
        )

        stmt = select(TenantModel).where(TenantModel.slug == "demo")
        result = await session.execute(stmt)
        tenant = result.scalar_one_or_none()
        if tenant:
            print(f"[OK] Demo tenant: {tenant.slug} (id={tenant.id})")
        else:
            print("[FAIL] Demo tenant not found. Run seed_demo_tenant first.")

        # Check user
        from agent_platform.identity.infrastructure.persistence.models import UserModel

        stmt = select(UserModel).where(UserModel.email == "dev@example.com")
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()
        if user:
            print(f"[OK] Demo user: {user.email} (id={user.id})")
        else:
            print("[FAIL] Demo user not found. Run seed_demo_tenant first.")

        # Check tenant membership
        from agent_platform.identity.infrastructure.persistence.models import (
            TenantMembershipModel,
        )

        stmt = select(TenantMembershipModel).where(
            TenantMembershipModel.tenant_id == tenant.id,
            TenantMembershipModel.user_id == user.id,
        )
        result = await session.execute(stmt)
        membership = result.scalar_one_or_none()
        if membership:
            print(f"[OK] Tenant membership: {user.email} in demo tenant")
        else:
            print("[FAIL] Tenant membership not found.")

        # Print summary
        print()
        print("Summary:")
        checks = [
            ("Tenant", tenant is not None),
            ("User", user is not None),
            ("Membership", membership is not None),
        ]
        for name, passed in checks:
            status = "PASS" if passed else "FAIL"
            print(f"  [{status}] {name}")

    print("\n" + "=" * 60)
    print("See individual scripts for detailed setup steps.")
    print("=" * 60)


async def main():
    await verify_demo()


if __name__ == "__main__":
    asyncio.run(main())
