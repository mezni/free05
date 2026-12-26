from sqlalchemy import UUID as SQLAlchemyUUID, String, Text, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column

from agent_platform.observability.domain.execution_event import ExecutionEvent
from agent_platform.infrastructure.persistence.base import Base


class ExecutionEventModel(Base):
    __tablename__ = "execution_events"

    id: Mapped[UUID] = mapped_column(SQLAlchemyUUID(as_uuid=False), primary_key=True)
    tenant_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=False), nullable=False, index=True
    )
    execution_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=False), nullable=False, index=True
    )
    sequence: Mapped[int] = mapped_column(nullable=False)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(nullable=False)
    trace_id: Mapped[UUID] = mapped_column(
        SQLAlchemyUUID(as_uuid=False), nullable=True, index=True
    )
    span_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    payload: Mapped[str] = mapped_column(
        String(500), nullable=True
    )  # JSON stored as string for simplicity

    __table_args__ = (
        Index(
            "ix_execution_events_exec_sequence",
            "execution_id",
            "sequence",
        ),
    )


EOF
