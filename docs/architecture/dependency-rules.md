# Architecture Dependency Rules

1. Domain code must not import FastAPI or SQLAlchemy.
2. Application services depend on domain abstractions.
3. Infrastructure implements interfaces defined by inner layers.
4. API routes must remain thin.
5. Business logic must not live in API controllers.
6. Cross-module communication uses explicit interfaces.
7. SDK must not import backend internals.
8. Agent implementations cannot directly execute tools.
9. All tool calls must pass through the Tool Gateway.
10. Published agent versions are immutable.
11. Secrets must never be stored in agent YAML.
12. Every execution must have an execution ID and trace ID.
