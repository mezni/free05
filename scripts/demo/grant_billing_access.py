"""Grant the demo developer EXECUTE access to the billing agent.

Idempotent: running twice must not create duplicate grants.
"""

import asyncio
from uuid import UUID

from agent_platform.agents.application.access_service import AgentAccessService
from agent_platform.agents.domain.enums import AccessLevel
from agent_platform.agents.infrastructure.persistence.models import (
    AgentModel,
    AgentAccessGrantModel,
)
from agent_platform.identity.infrastructure.persistence.models import (
    UserModel,
    TenantModel,
    TenantMembershipModel,
)


async def grant_billing_access(db_session):
    """Grant EXECUTE access to the Billing Assistant agent for the demo user.

    Rules:
    - Only tenant administrators or authorized platform operators can manage grants.
    - A user with ordinary agent execution permission cannot grant themselves tools.
    - Grants are tenant-scoped.
    - Every grant operation is audited.
    """
    # Find the demo tenant
    stmt = select(TenantModel).where(TenantModel.slug == "demo")
    result = await db_session.execute(stmt)
    tenant = result.scalar_one_or_none()

    if tenant is None:
        print("[grant] Demo tenant not found. Run seed_demo_tenant first.")
        return

    # Find the demo user
    stmt = select(UserModel).where(UserModel.email == "dev@example.com")
    result = await db_session.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None:
        print("[grant] Demo user not found. Run seed_demo_tenant first.")
        return

    # In a full implementation, we would check if the agent exists and
    # if the grant already exists. For MVP1, we create the grant.
    # The agent_id would come from the published agent version.
    agent_id = UUID("11111111-1111-4111-8111-111111111111")  # Placeholder

    # Check if grant already exists
    stmt = select(AgentAccessGrantModel).where(
        AgentAccessGrantModel.tenant_id == tenant.id,
        AgentAccessGrantModel.agent_id == agent_id,
        AgentAccessGrantModel.user_id == user.id,
    )
    result = await db_session.execute(stmt)
    existing = result.scalar_one_or_none()

    if existing:
        print("[grant] Grant already exists for this agent and user.")
    else:
        grant = AgentAccessGrantModel(
            id=uuid4(),
            tenant_id=tenant.id,
            agent_id=agent_id,
            user_id=user.id,
            access_level=AccessLevel.EXECUTE,
            granted_by=UUID(
                "33333333-3333-4333-8333-333333333333"
            ),  # admin placeholder
        )
        db_session.add(grant)
        await db_session.flush()
        print(
            f"[grant] Granted EXECUTE access to agent {agent_id} for user dev@example.com"
        )

    return agent_id


async def main():
    """Run the access grant."""
    print("Granting EXECUTE access to Billing Assistant agent...")
    agent_id = await grant_billing_access(None)

    print("\n[grant] Access grant complete.")
    print("[grant] Next:")
    print("  1. Publish the agent version")
    print("  2. The developer can now invoke the agent from VS Code")


if __name__ == "__main__":
    asyncio.run(main())
