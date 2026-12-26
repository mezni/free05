from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import UUID as SQLAlchemyUUID, String, Text, Index, or_, text
from sqlalchemy.orm import Mapped, mapped_column

from agent_platform.infrastructure.persistence.base import Base, TimestampMixin


class ExecutionModel(TimestampMixin, Base):
    __tablename__ = "executions"

    id: Mapped[UUID] = mapped_column(SQLAlchemyUUID(as_uuid=False), primary_key=True)
    tenant_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=False), nullable=False
    )
    agent_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=False), nullable=False
    )
    agent_version_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=False), nullable=False
    )
    requested_by: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=False), nullable=False
    )
    trace_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=False), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    input_payload: Mapped[str] = mapped_column(Text, nullable=False)
    output_payload: Mapped[str | None] = mapped_column(Text, nullable=True)
    idempotency_key: Mapped[str | None] = mapped_column(String(255), nullable=True)
    error_code: Mapped[str | None] = mapped_column(String(100), nullable=True)
    worker_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    lease_expires_at: Mapped[datetime | None] = mapped_column(nullable=True)
    heartbeat_at: Mapped[datetime | None] = mapped_column(nullable=True)
    attempt_count: Mapped[int] = mapped_column(nullable=False, default=0)

    __table_args__ = (
        Index(
            "ix_executions_tenant_status",
            "tenant_id",
            "status",
        ),
        Index("ix_executions_trace_id", "trace_id"),
        Index(
            "ix_executions_lease_expires",
            "lease_expires_at",
            postgresql_where=text("lease_expires_at IS NOT NULL"),
        ),
    )
