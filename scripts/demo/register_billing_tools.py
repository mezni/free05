"""Register billing tools in the platform catalog.

Idempotent: running twice must not create duplicate catalog entries.
"""

import asyncio
from uuid import UUID

from agent_platform.tools.application.ports import ToolCatalogPort
from agent_platform.tools.infrastructure.adapters.github import GitHubAdapter
from agent_platform.tools.infrastructure.adapters.mcp import MCPAdapter
from agent_platform.tools.infrastructure.adapters.rest import RESTAdapter
from agent_platform.tools.infrastructure.registry.registry import TrustedHookRegistry
from agent_platform.hooks.infrastructure.registry.builtin_hooks import (
    validate_invoice,
    sanitize_result,
)


async def register_billing_tools(db_session):
    """Register the GitHub tool adapters and hook implementations."""

    # Register GitHub adapter (read + create PR)
    github_adapter = GitHubAdapter(organization_allowlist=["acme/billing-service"])

    # Register REST adapter (SSRF-protected)
    rest_adapter = RESTAdapter(
        allowed_hosts=[],
        allow_http=False,
        allow_redirects=False,
    )

    # Register MCP adapter (registered servers only)
    mcp_adapter = MCPAdapter(
        registered_servers={},
        tool_allowlist={},
    )

    # Register built-in hooks
    hook_registry = TrustedHookRegistry()
    hook_registry.register("billing.validate_invoice", "1.0.0", validate_invoice)
    hook_registry.register("billing.sanitize_result", "1.0.0", sanitize_result)

    # In a full implementation, these would be persisted to the catalog table.
    # For MVP1, we register them in-process and the platform startup
    # bootstraps the permanent registries.
    print("[tools] Registered GitHub adapter (github.v1)")
    print("[tools] Registered REST adapter (rest.registered_api.v1)")
    print("[tools] Registered MCP adapter (mcp.registered_server.v1)")
    print(
        "[tools] Registered billing hooks (billing.validate_invoice, billing.sanitize_result)"
    )

    return {
        "github_adapter": github_adapter,
        "rest_adapter": rest_adapter,
        "mcp_adapter": mcp_adapter,
        "hook_registry": hook_registry,
    }


async def main():
    """Run the tool registration."""
    from agent_platform.infrastructure.persistence.base import Base
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

    database_url = "sqlite+aiosqlite:///:memory:"

    engine = create_async_engine(database_url, echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_sessionmaker(engine, expire_on_commit=False)() as session:
        await register_billing_tools(session)

    print("\n[tools] Billing tools registered successfully.")


if __name__ == "__main__":
    asyncio.run(main())
