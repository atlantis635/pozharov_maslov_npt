from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from incident_system.db.models import Incident


class IncidentRepository:
    def __init__(self, session: Session):
        self.session = session

    def create(
        self,
        number: str,
        equipment_id: int,
        author_id: int,
        title: str,
        description: str,
        category: str,
        impact: str,
        priority: str,
        priority_reason: str,
        detected_at: datetime,
    ) -> Incident:
        if self.get_by_number(number) is not None:
            raise ValueError(
                f"Инцидент с номером '{number}' уже существует"
            )

        incident = Incident(
            number=number,
            equipment_id=equipment_id,
            author_id=author_id,
            title=title,
            description=description,
            category=category,
            impact=impact,
            status="new",
            priority=priority,
            priority_reason=priority_reason,
            detected_at=detected_at,
        )

        self.session.add(incident)
        self.session.flush()

        return incident

    def get_by_id(self, incident_id: int) -> Incident | None:
        return self.session.get(Incident, incident_id)

    def get_by_number(self, number: str) -> Incident | None:
        statement = select(Incident).where(
            Incident.number == number
        )

        return self.session.scalar(statement)

    def list_all(
        self,
        status: str | None = None,
        equipment_id: int | None = None,
        category: str | None = None,
    ) -> list[Incident]:
        statement = select(Incident)

        if status is not None:
            statement = statement.where(
                Incident.status == status
            )

        if equipment_id is not None:
            statement = statement.where(
                Incident.equipment_id == equipment_id
            )

        if category is not None:
            statement = statement.where(
                Incident.category == category
            )

        statement = statement.order_by(
            Incident.created_at.desc(),
            Incident.id.desc(),
        )

        return list(self.session.scalars(statement))

    def update(
        self,
        incident: Incident,
        title: str,
        description: str,
    ) -> Incident:
        if incident.status in ("closed", "cancelled"):
            raise ValueError(
                "Закрытый или отменённый инцидент нельзя редактировать"
            )

        incident.title = title
        incident.description = description

        self.session.flush()

        return incident

    def delete(self, incident: Incident) -> None:
        self.session.delete(incident)
        self.session.flush()
