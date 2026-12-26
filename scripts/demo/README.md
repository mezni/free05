# Demo Setup and Execution Guide

## Prerequisites

- Docker and Docker Compose installed
- Python 3.12+ with `uv` package manager
- VS Code with the Agent Platform extension

## 1. Start Infrastructure

```bash
# From the repository root
docker compose up --build -d
```

This starts:
- PostgreSQL database
- API server (FastAPI on port 8000)
- Portal (frontend on port 5173)
- OpenTelemetry Collector (optional)

Verify services:
```bash
docker compose ps
```

Check health:
```bash
curl --fail http://localhost:8000/health/live
curl --fail http://localhost:8000/health/ready
```

## 2. Apply Database Migrations

```bash
uv run --package agent-platform-backend alembic upgrade head
```

## 3. Validate Platform Health

```bash
curl --fail http://localhost:8000/health/live
curl --fail http://localhost:8000/health/ready
```

## 4. Register Catalog Tools and Hooks

```bash
uv run python scripts/demo/register_billing_tools.py
uv run python scripts/demo/register_billing_hooks.py
```

These scripts register:
- GitHub adapter (read + create PR)
- REST adapter (SSRF-protected)
- MCP adapter (registered servers only)
- Billing hooks (validate_invoice, sanitize_result)

## 5. Seed Tenant and Agent

```bash
uv run python scripts/demo/seed_demo_tenant.py
uv run python scripts/demo/register_billing_agent.py
uv run python scripts/demo/grant_billing_access.py
```

This creates:
- Demo tenant (`demo`)
- Demo developer (`dev@example.com`)
- Billing Assistant agent definition
- EXECUTE access grant

## 6. Verify the Setup

```bash
uv run python scripts/demo/verify_demo.py
```

Expected output: all checks PASS.

## 7. Run the Demo Execution (from VS Code)

1. Open VS Code with the Agent Platform extension installed
2. Press `F5` to launch the Extension Development Host
3. Command Palette -> `Agent Platform: Set Access Token`
4. Paste a short-lived access token
5. Command Palette -> `Agent Platform: Run Agent`
6. Enter input (or accept the example):
   ```json
   {
     "task": "Review the billing changes and prepare a pull request",
     "repository": "acme/billing-service",
     "base_branch": "main",
     "head_branch": "feature/invoice-validation"
   }
   ```
7. Choose "Monitor" to watch the execution progress
8. View the trace in the Agent Platform portal at `http://localhost:5173/executions/{execution_id}`

## 8. Python SDK Example

```bash
cd examples/billing-agent

export AGENT_PLATFORM_URL="http://localhost:8000"
export AGENT_PLATFORM_TENANT_ID="<tenant-uuid from seed>"
export AGENT_PLATFORM_AGENT_ID="<agent-uuid from register>"
export AGENT_PLATFORM_VERSION_ID="<published-version-uuid>"
export AGENT_PLATFORM_TOKEN="<short-lived-token>"

uv run python run.py
```

Expected output:
```json
{
    "execution_id": "<uuid>",
    "trace_id": "<uuid>",
    "status": "succeeded"
}
```

The execution should create a pull request in the approved repository
(acme/billing-service) through the Tool Gateway.

## Demo Script Workflow Summary

1. **Infrastructure**: `docker compose up --build -d`
2. **Migrations**: `alembic upgrade head`
3. **Tools**: `register_billing_tools.py`
4. **Hooks**: `register_billing_hooks.py`
5. **Tenant + Agent**: `seed_demo_tenant.py` + `register_billing_agent.py`
6. **Access**: `grant_billing_access.py`
7. **Verify**: `verify_demo.py`
8. **Execute**: VS Code extension or SDK

## Security Notes

- Never print tokens or secret values from these scripts
- Output contains resource IDs, safe status messages, and configuration references
- The GitHub adapter uses a technical identity with scoped permissions
- Repository access is restricted to the allowlist (`acme/billing-service`)
- Credentials are resolved only after authorization (gateway-enforced)