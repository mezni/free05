from uuid import UUID

from sqlalchemy import UUID as SQLAlchemyUUID, String, Text, Index
from sqlalchemy.orm import Mapped, mapped_column

from agent_platform.infrastructure.persistence.base import Base, TimestampMixin


class ExecutionModel(TimestampMixin, Base):
    __tablename__ = "executions"

    id: Mapped[UUID] = mapped_column(SQLAlchemyUUID(as_uuid=False), primary_key=True)
    tenant_id: Mapped[UUID] = mapped_column(SQLAlchemyUUID(as_uuid=False), nullable=False)
    agent_id: Mapped[UUID] = mapped_column(SQLAlchemyUUID(as_uuid=False), nullable=False)
    agent_version_id: Mapped[UUID] = mapped_column(SQLAlchemyUUID(as_uuid=False), nullable=False)
    requested_by: Mapped[UUID] = mapped_column(SQLAlchemyUUID(as_uuid=False), nullable=False)
    trace_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=False), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    input_payload: Mapped[str] = mapped_column(Text, nullable=False)
    idempotency_key: Mapped[str | None] = mapped_column(String(255), nullable=True)
    error_code: Mapped[str | None] = mapped_column(String(100), nullable=True)

    __table_args__ = (
        Index(
            "ix_executions_tenant_published",
            "tenant_id",
            "status",
        ),
        Index(
            "ix_executions_trace_id",
            "trace_id",
        ),
    )
