from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, false, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from incident_system.db.models.base import Base


class IncidentAssignee(Base):
    __tablename__ = "incident_assignees"

    incident_id: Mapped[int] = mapped_column(
        ForeignKey("incidents.id", ondelete="RESTRICT"),
        primary_key=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        primary_key=True,
    )

    is_lead: Mapped[bool] = mapped_column(
        Boolean,
        server_default=false(),
        nullable=False,
    )

    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )



# ==================== СВЯЗИ ====================

    # Инцидент, на который назначен инженер.
    incident: Mapped["Incident"] = relationship(
        back_populates="assignments",
    )

    # Назначенный инженер.
    user: Mapped["User"] = relationship(
        back_populates="assignments",
    )