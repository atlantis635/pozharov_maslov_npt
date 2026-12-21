from sqlalchemy import Boolean, CheckConstraint, String, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from incident_system.db.models.base import Base


class Equipment(Base):
    __tablename__ = "equipment"

    __table_args__ = (
        CheckConstraint(
            "criticality BETWEEN 1 AND 3",
            name="ck_equipment_criticality",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    inventory_number: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    equipment_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    location: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    criticality: Mapped[int] = mapped_column(
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default=true(),
        nullable=False,
    )



# ==================== СВЯЗИ ====================

    # Инциденты, связанные с оборудованием.
    incidents: Mapped[list["Incident"]] = relationship(
        back_populates="equipment",
    )