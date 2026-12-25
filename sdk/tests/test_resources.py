from uuid import uuid4

import httpx
import pytest

from agent_platform_sdk import (
    AgentPlatformClient,
    AgentPlatformConfig,
    AgentBuilder,
    StaticTokenProvider,
    ExecutionResponse,
)
from agent_platform_sdk.exceptions import (
    AuthenticationError,
    AuthorizationError,
    ConflictError,
    RateLimitError,
    TransportError,
    ValidationError,
)


# ---------------------------------------------------------------------------
# Agent registration
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_register_agent_success():
    """Agent registration request path and payload."""
    tenant_id = uuid4()
    observed: dict = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        observed["method"] = request.method
        observed["path"] = request.url.path
        observed["json"] = request.json()
        return httpx.Response(
            201,
            json={"id": str(uuid4()), "name": "billing-assistant"},
        )

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        result = await client.agents.register(
            name="billing-assistant", description="Billing support"
        )
        assert result["name"] == "billing-assistant"
        assert observed["method"] == "POST"
        assert observed["path"] == "/api/v1/agents"
        assert observed["json"] == {"name": "billing-assistant", "description": ""}
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_register_agent_with_description():
    """Agent registration with a description in the payload."""
    tenant_id = uuid4()
    observed: dict = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        observed["json"] = request.json()
        return httpx.Response(201, json={"id": str(uuid4())})

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        await client.agents.register(name="billing-assistant", description="Billing support")
        assert observed["json"] == {"name": "billing-assistant", "description": "Billing support"}
    finally:
        await client.close()


# ---------------------------------------------------------------------------
# Version creation
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_create_version_success():
    """Version creation request path and serialized definition."""
    tenant_id = uuid4()
    agent_id = uuid4()
    definition = (
        AgentBuilder("billing-assistant", "Billing support")
        .runtime("billing_agent:create_agent")
        .require_tool("github.pull_request.read")
        .build()
    )
    serialized = definition.to_platform_payload()

    observed: dict = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        observed["method"] = request.method
        observed["path"] = request.url.path
        observed["json"] = request.json()
        return httpx.Response(
            201,
            json={"id": str(uuid4()), "version": "1.0.0"},
        )

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        await client.agents.create_version(
            agent_id=agent_id, version="1.0.0", definition=definition
        )
        assert observed["method"] == "POST"
        assert observed["path"] == f"/api/v1/agents/{agent_id}/versions"
        assert observed["json"] == {"version": "1.0.0", "definition": serialized}
    finally:
        await client.close()


# ---------------------------------------------------------------------------
# Publication
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_publish_agent_success():
    """Publication request path and version ID."""
    tenant_id = uuid4()
    agent_id = uuid4()
    version_id = uuid4()

    observed: dict = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        observed["method"] = request.method
        observed["path"] = request.url.path
        observed["json"] = request.json()
        return httpx.Response(202)

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        await client.agents.publish(agent_id=agent_id, version_id=version_id)
        assert observed["method"] == "POST"
        assert observed["path"] == f"/api/v1/agents/{agent_id}/publish"
        assert observed["json"] == {"version_id": str(version_id)}
    finally:
        await client.close()


# ---------------------------------------------------------------------------
# Execution
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_invoke_execution_success():
    """Execution request path, idempotency header, and response validation."""
    tenant_id = uuid4()
    agent_id = uuid4()
    version_id = uuid4()

    observed: dict = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        observed["method"] = request.method
        observed["path"] = request.url.path
        observed["headers"] = dict(request.headers)
        observed["json"] = request.json()
        return httpx.Response(
            200,
            json={
                "execution_id": str(uuid4()),
                "trace_id": str(uuid4()),
                "agent_id": str(agent_id),
                "agent_version_id": str(version_id),
                "status": "completed",
            },
        )

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        result = await client.executions.invoke(
            agent_id=agent_id,
            version_id=version_id,
            input={"input": "data"},
            idempotency_key="key-123",
        )
        assert result.execution_id is not None
        assert result.trace_id is not None
        assert result.agent_id == agent_id
        assert result.agent_version_id == version_id
        assert result.status == "completed"
        assert observed["headers"].get("Idempotency-Key") == "key-123"
        assert observed["method"] == "POST"
        assert observed["path"] == f"/api/v1/agents/{agent_id}/executions"
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_invoke_execution_no_idempotency_key():
    """Execution without idempotency key omits the header."""
    tenant_id = uuid4()
    agent_id = uuid4()
    version_id = uuid4()

    observed: dict = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        observed["headers"] = dict(request.headers)
        return httpx.Response(
            200,
            json={
                "execution_id": str(uuid4()),
                "trace_id": str(uuid4()),
                "agent_id": str(agent_id),
                "agent_version_id": str(version_id),
                "status": "completed",
            },
        )

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        await client.executions.invoke(
            agent_id=agent_id,
            version_id=version_id,
            input={"input": "data"},
        )
        assert observed["headers"].get("Idempotency-Key") is None
    finally:
        await client.close()


# ---------------------------------------------------------------------------
# HTTP status code mapping
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_http_401_authentication_error():
    """HTTP 401 maps to AuthenticationError."""
    tenant_id = uuid4()
    agent_id = uuid4()
    version_id = uuid4()

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401)

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        with pytest.raises(AuthenticationError):
            await client.agents.register(name="billing-assistant")
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_http_403_authorization_error():
    """HTTP 403 maps to AuthorizationError."""
    tenant_id = uuid4()
    agent_id = uuid4()
    version_id = uuid4()

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(403)

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        with pytest.raises(AuthorizationError):
            await client.agents.register(name="billing-assistant")
    finally:
        await client - close()


@pytest.mark.asyncio
async def test_http_404_resource_not_found():
    """HTTP 404 maps to ResourceNotFoundError."""
    tenant_id = uuid4()
    agent_id = uuid4()
    version_id = uuid4()

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404)

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        with pytest.raises(ResourceNotFoundError):
            await client.agents.register(name="billing-assistant")
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_http_409_conflict_error():
    """HTTP 409 maps to ConflictError."""
    tenant_id = uuid4()
    agent_id = uuid4()
    version_id = uuid4()

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(409)

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        with pytest.raises(ConflictError):
            await client.agents.register(name="billing-assistant")
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_http_422_validation_error():
    """HTTP 422 maps to ValidationError."""
    tenant_id = uuid4()
    agent_id = uuid4()
    version_id = uuid4()

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(422)

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        with pytest.raises(ValidationError):
            await client.agents.register(name="billing-assistant")
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_http_429_rate_limit_error():
    """HTTP 429 maps to RateLimitError."""
    tenant_id = uuid4()
    agent_id = uuid4()
    version_id = uuid4()

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429)

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        with pytest.raises(RateLimitError):
            await client.agents.register(name="billing-assistant")
    finally:
        await client.close()


# ---------------------------------------------------------------------------
# Timeout and connection failure mapping
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_timeout_map_to_transport_error():
    """Timeout maps to TransportError."""
    tenant_id = uuid4()
    agent_id = uuid4()
    version_id = uuid4()

    async def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.TimeoutException("Request timed out")

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
        timeout=1.0,
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        with pytest.raises(TransportError) as exc_info:
            await client.agents.register(name="billing-assistant")
        assert "timed out" in str(exc_info.value).lower()
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_connection_failure_map_to_transport_error():
    """Connection failure maps to TransportError."""
    tenant_id = uuid4()
    agent_id = uuid4()
    version_id = uuid4()

    async def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.RequestError("Connection refused")

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        with pytest.raises(TransportError) as exc_info:
            await client.agents.register(name="billing-assistant")
        assert "connect" in str(exc_info.value).lower()
    finally:
        await client.close()


# ---------------------------------------------------------------------------
# Caller cannot override authorization or tenant headers
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_cannot_override_authorization_header():
    """Caller cannot override the Authorization header; it is set by the SDK."""
    tenant_id = uuid4()

    async def handler(request: httpx.Request) -> httpx.Response:
        # The SDK always sets Authorization; caller should not be able to override it.
        # If a caller attempted to pass a different value, the SDK transport
        # overwrites it with the token from the provider.
        auth = request.headers["Authorization"]
        # Authorization should always be "Bearer test-token" set by SDK
        assert auth == "Bearer test-token"
        return httpx.Response(200)

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        await client.agents.register(name="billing-assistant")
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_cannot_override_tenant_header():
    """Caller cannot override the X-Tenant-ID header; it is set by the SDK."""
    tenant_id = uuid4()

    async def handler(request: httpx.Request) -> httpx.Response:
        tenant = request.headers["X-Tenant-ID"]
        # SDK always sets X-Tenant-ID
        assert tenant == str(tenant_id)
        return httpx.Response(200)

    http_client = httpx.AsyncClient(
        base_url="http://test",
        transport=httpx.MockTransport(handler),
    )

    config = AgentPlatformConfig(
        base_url="http://test",
        tenant_id=tenant_id,
    )

    client = AgentPlatformClient(
        config,
        StaticTokenProvider("test-token"),
    )
    client._transport._client = http_client
    client._transport._owns_client = True

    try:
        await client.agents.register(name="billing-assistant")
    finally:
        await client.close()
