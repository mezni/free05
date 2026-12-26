# MVP1 Integration Checklist

## Control plane
- [ ] Authentication validates issuer, audience and token expiry.
- [ ] Tenant membership is resolved from persistence.
- [ ] Agent access is checked at execution submission.
- [ ] Agent access is checked again by the worker.
- [ ] Published agent versions are immutable.

## Execution
- [ ] Execution and outbox records are committed atomically.
- [ ] Worker claims are concurrency-safe.
- [ ] Duplicate messages do not execute an operation twice.
- [ ] Execution state transitions are validated.
- [ ] Failed execution is not overwritten by a retry.

## Hooks
- [ ] Hook references are validated during publication.
- [ ] Hook implementations are platform-owned.
- [ ] Hook authorization and policy failures fail closed.
- [ ] After-execution hooks run when runtime execution fails.

## Tools
- [ ] Tool requirements do not grant permissions.
- [ ] Tool grants are tenant-scoped.
- [ ] Grant revocation takes effect on the next authorization check.
- [ ] Credentials are resolved only after authorization.
- [ ] All operations pass through Tool Gateway.
- [ ] Adapter and resource scopes are enforced.

## Secrets
- [ ] No secret values in agent definitions.
- [ ] Secret access is audited.
- [ ] Credentials are never exposed to the agent or LLM.
- [ ] Credential rotation works without changing agent versions.

## Observability
- [ ] API and worker share trace context.
- [ ] Lifecycle events are persisted.
- [ ] Tool authorization decisions are visible.
- [ ] Sensitive payloads are redacted.
- [ ] Portal trace access is tenant-authorized.

## Developer experience
- [ ] Python SDK uses the published API contract.
- [ ] VS Code extension authenticates securely.
- [ ] Execution status polling works.
- [ ] Trace links open the correct execution.
