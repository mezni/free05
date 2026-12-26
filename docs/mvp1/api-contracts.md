# MVP1 API Contracts

## Canonical contracts for each boundary. Do not let SDK, extension, API, and worker independently invent field names or response shapes.

---

## 1. Execution Submission

### Request — JSON POST body

```json
{
  "version_id": "published-agent-version-uuid",
  "input": {
    "task": "Review the billing changes and prepare a pull request",
    "repository": "acme/billing-service",
    "base_branch": "main",
    "head_branch": "feature/invoice-validation"
  }
}
```

### Response — HTTP 202 Accepted

```json
{
  "execution_id": "execution-uuid",
  "trace_id": "trace-id",
  "agent_id": "agent-uuid",
  "agent_version_id": "agent-version-uuid",
  "status": "queued"
}
```

### Contract ownership

| Contract | Owner |
|---|---|
| Agent definition | Python SDK |
| Agent publication | Registry API |
| Execution submission | Execution API |
| Execution state | Execution domain |

### Important notes

- The backend must derive the tenant, requesting user, and permissions from the authenticated principal. **Never** accept those fields from the JSON request.
- The `status` field uses present-tense values: `queued`, `running`, `succeeded`, `failed`, `timed_out`.
- The `trace_id` must be a UUID string that is consistent across API response, execution record, outbox event, and worker logs.

---

## 2. Execution Status

### GET /api/v1/executions/{execution_id}

```json
{
  "execution_id": "execution-uuid",
  "trace_id": "trace-id",
  "status": "succeeded",
  "result": {
    "summary": "Pull request created",
    "pull_request_url": "https://github.com/acme/billing-service/pull/123"
  },
  "error_code": null
}
```

### Contract ownership

| Contract | Owner |
|---|---|
| Execution state | Execution domain |

### Important notes

- The example URL is illustrative, not a real PR.
- `result` contains sanitized output only. No raw prompts, credentials, or full inputs.
- `error_code` is `null` for successful executions; otherwise a stable error code string.
- The backend must re-fetch execution state from the database on each GET (not serve stale in-memory state).

---

## 3. Execution Events

### GET /api/v1/executions/{execution_id}/events

Paginated, ordered sequence:

```json
{
  "items": [
    {
      "sequence": 1,
      "event_type": "execution.started",
      "occurred_at": "2026-12-25T15:00:00Z",
      "attributes": {}
    },
    {
      "sequence": 2,
      "event_type": "hook.completed",
      "occurred_at": "2026-12-25T15:00:01Z",
      "attributes": {
        "hook_identifier": "billing.validate_invoice"
      }
    },
    {
      "sequence": 3,
      "event_type": "tool.authorization.allowed",
      "occurred_at": "2026-12-25T15:00:02Z",
      "attributes": {
        "tool_identifier": "github.pull_request.create"
      }
    }
  ],
  "next_cursor": null
}
```

### Contract ownership

| Contract | Owner |
|---|---|
| Event envelope | Observability module |

### Important notes — **Redaction policy**

- **SAFE_EVENT_FIELDS** allowlist: `step_name`, `tool_name`, `outcome`, `duration_ms`, `error_code`, `retry_count`
- **Never include** in event attributes: `prompt`, `authorization_header`, `api_key`, `secret_value`, `full_input`, `customer_data`, raw repository contents
- Only approved fields should enter the persisted event payload. This is a defense-in-depth measure, not a substitute for data classification and access controls.

---

## 4. Tool Authorization (Gateway)

### Request — ToolInvocationRequest

```json
{
  "execution_id": "execution-uuid",
  "agent_id": "agent-uuid",
  "agent_version_id": "agent-version-uuid",
  "tool_identifier": "github.pull_request.create",
  "tool_version": "1.0",
  "arguments": {
    "repository": "acme/billing-service",
    "base": "main",
    "head": "feature/invoice-validation",
    "title": "Billing review: invoice validation",
    "body": "Review summary..."
  },
  "idempotency_key": "uuid"
}
```

### Response — ToolInvocationResult

```json
{
  "call_id": "call-uuid",
  "status": "succeeded",
  "output": {
    "html_url": "https://github.com/acme/billing-service/pull/123",
    "number": 123
  },
  "error_code": null
}
```

### Contract ownership

| Contract | Owner |
|---|---|
| Tool authorization | Tool Gateway |
| Tool execution | Trusted adapter |

### Important notes

- The gateway **independently authorizes** every invocation, regardless of what the agent definition declares.
- Credential resolution must **not** precede authorization.
- Adapters are platform-installed implementations, not Python code supplied by an agent.
- Response must not include credentials, internal exception messages, raw HTTP authorization headers, or unredacted provider responses.

---

## 5. Agent Definition (SDK)

### Tool requirement declaration

```json
{
  "tools": [
    {
      "identifier": "github.pull_request.read",
      "version": "1.0",
      "required": true
    },
    {
      "identifier": "github.pull_request.create",
      "version": "1.0",
      "required": true
    }
  ]
}
```

### Class contract (Python SDK)

```python
from agent_platform_sdk import AgentBuilder
from agent_platform_sdk.definitions.models import ToolRequirement

agent = (
    AgentBuilder("billing-review")
    .require_tool(
        ToolRequirement(
            identifier="github.pull_request.read",
            version="1.0",
            required=True,
        )
    )
    .require_tool(
        ToolRequirement(
            identifier="github.pull_request.create",
            version="1.0",
            required=True,
        )
    )
    .build()
)
```

### Contract ownership

| Contract | Owner |
|---|---|
| Agent definition | Python SDK |

### Important notes

- The serialized definition can contain: `identifier`, `version`, `required`
- It must **not** contain: `granted`, `allowed`, `credential_value`, `access_token`, arbitrary adapter class names, executable Python source, arbitrary endpoint URLs
- The SDK is a declaration and invocation client, **not** an authorization authority.

---

## 6. Hook Definition (SDK)

### Tool requirement declaration

```json
{
  "hooks": [
    {
      "identifier": "billing.validate_invoice",
      "version": "1.0",
      "point": "before_execution",
      "order": 10
    }
  ]
}
```

### Class contract (Python SDK)

```python
from agent_platform_sdk import AgentBuilder
from agent_platform_sdk.definitions.models import HookReference

agent = (
    AgentBuilder("invoice-review")
    .runtime("billing.invoice-review.v1")
    .hooks(
        HookReference(
            identifier="billing.validate_invoice",
            version="1.0",
            point="before_execution",
            order=10,
        )
    )
    .build()
)
```

### Contract ownership

| Contract | Owner |
|---|---|
| Hook definitions | Python SDK |

### Important notes

- The SDK must accept typed `HookReference` and reject duplicate references or duplicate order positions.
- This is a schema change from the earlier string-tuple contract. Do not silently reinterpret old string values.

---

## 7. Tool Grant (Administrative API)

### POST /api/v1/agents/{agent_id}/tools/grants

```json
{
  "tool_identifier": "github.pull_request.create",
  "tool_version": "1.0",
  "allowed_actions": ["create"],
  "resource_scopes": ["acme/billing-service"]
}
```

### Response

```json
{
  "id": "grant-uuid",
  "tenant_id": "tenant-uuid",
  "tool_identifier": "github.pull_request.create",
  "tool_version": "1.0",
  "subject_type": "agent",
  "subject_id": "agent-uuid",
  "allowed_actions": ["create"],
  "resource_scopes": ["acme/billing-service"],
  "active": true,
  "granted_by": "admin-uuid",
  "created_at": "2026-12-25T15:00:00Z"
}
```

### Contract ownership

| Contract | Owner |
|---|---|
| Tool grants | Administrative API |

### Important notes

- Only tenant administrators or authorized platform operators can manage grants.
- A user with ordinary agent execution permission cannot grant themselves tools.
- Every grant/revoke operation is audited.
- A grant cannot authorize a tool version that is inactive or unavailable.

---

## 8. Secret Reference (SDK / Agent Definition)

```yaml
security:
  secret_references:
    - github-billing-app-private-key
```

### SecretValue contract

```python
from agent_platform.secrets.domain.references import SecretReference, SecretValue

ref = SecretReference(provider="docker", reference="github-billing-app-private-key")
secret = resolver.resolve(reference=ref)  # Returns SecretValue
# Only reveal to adapter at execution time
value = secret.reveal_for_adapter()
```

### Contract ownership

| Contract | Owner |
|---|---|
| Secret references | Agent definition |
| Credential resolution | Credential Resolver |

### Important notes

- The reference alone does **not** authorize access. The credential resolver must verify:
  1. The reference is registered for the tenant
  2. The agent is permitted to use the credential profile
  3. The tool catalog entry requires that profile
  4. The identity is allowed to access the secret
  5. The requested operation is authorized
- Secrets must **never** be included in LLM prompts, tool results, trace attributes, logs, exception messages, or audit event payloads.
- Support two identity modes: Service identity (required for MVP1) and Delegated identity (interface only initially).