from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from incident_system.db.models.base import Base


class Incident(Base):
    __tablename__ = "incidents"

    __table_args__ = (
        CheckConstraint(
            "category IN ("
            "'equipment_failure', "
            "'parameter_deviation', "
            "'communication_loss', "
            "'quality_deviation', "
            "'safety_risk', "
            "'other'"
            ")",
            name="ck_incidents_category",
        ),
        CheckConstraint(
            "impact IN ('minor', 'degraded', 'stopped')",
            name="ck_incidents_impact",
        ),
        CheckConstraint(
            "status IN ("
            "'new', 'in_progress', 'resolved', 'closed', 'cancelled'"
            ")",
            name="ck_incidents_status",
        ),
        CheckConstraint(
            "priority IN ('low', 'medium', 'high', 'critical')",
            name="ck_incidents_priority",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    number: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        nullable=False,
    )

    equipment_id: Mapped[int] = mapped_column(
        ForeignKey("equipment.id", ondelete="RESTRICT"),
        nullable=False,
    )

    author_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    category: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    impact: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        server_default="new",
        nullable=False,
    )

    priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    priority_reason: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    root_cause: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    resolution: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    detected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    closed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )



# ==================== СВЯЗИ ====================

    # Автор инцидента.
    author: Mapped["User"] = relationship(
        back_populates="created_incidents",
    )

    # Оборудование, связанное с инцидентом.
    equipment: Mapped["Equipment"] = relationship(
        back_populates="incidents",
    )

    # Назначения инженеров на инцидент.
    assignments: Mapped[list["IncidentAssignee"]] = relationship(
        back_populates="incident",
    )

    # Комментарии к инциденту.
    comments: Mapped[list["Comment"]] = relationship(
        back_populates="incident",
    )

