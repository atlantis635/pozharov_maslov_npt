from sqlalchemy import select
from sqlalchemy.orm import Session

from incident_system.db.models import Incident, IncidentAssignee, User


class IncidentAssigneeRepository:
    def __init__(self, session: Session):
        self.session = session

    # Назначение инженера на инцидент.
    def create(
        self,
        incident_id: int,
        user_id: int,
        is_lead: bool = False,
    ) -> IncidentAssignee:
        incident = self.session.get(Incident, incident_id)

        if incident is None:
            raise ValueError("Инцидент не найден")

        if incident.status not in ("new", "in_progress"):
            raise ValueError(
                "Назначения можно менять только у нового инцидента "
                "или инцидента в работе"
            )

        user = self.session.get(User, user_id)

        if user is None:
            raise ValueError("Пользователь не найден")

        if user.role != "engineer" or not user.is_active:
            raise ValueError(
                "Исполнителем может быть только активный инженер"
            )

        if self.get(incident_id, user_id) is not None:
            raise ValueError(
                "Инженер уже назначен на этот инцидент"
            )

        assignment = IncidentAssignee(
            incident_id=incident_id,
            user_id=user_id,
            is_lead=is_lead,
        )

        self.session.add(assignment)
        self.session.flush()

        return assignment

    # Поиск конкретного назначения.
    def get(
        self,
        incident_id: int,
        user_id: int,
    ) -> IncidentAssignee | None:
        return self.session.get(
            IncidentAssignee,
            (incident_id, user_id),
        )

    # Получение назначений по инциденту.
    def list_by_incident(
        self,
        incident_id: int,
    ) -> list[IncidentAssignee]:
        statement = (
            select(IncidentAssignee)
            .where(IncidentAssignee.incident_id == incident_id)
            .order_by(IncidentAssignee.user_id)
        )

        return list(self.session.scalars(statement))

    # Получение назначений инженера.
    def list_by_user(
        self,
        user_id: int,
    ) -> list[IncidentAssignee]:
        statement = (
            select(IncidentAssignee)
            .where(IncidentAssignee.user_id == user_id)
            .order_by(IncidentAssignee.incident_id)
        )

        return list(self.session.scalars(statement))

    # Снятие назначения.
    def delete(self, assignment: IncidentAssignee) -> None:
        incident = assignment.incident

        if incident.status not in ("new", "in_progress"):
            raise ValueError(
                "Назначения можно менять только у нового инцидента "
                "или инцидента в работе"
            )

        if incident.status == "in_progress":
            assignments = self.list_by_incident(incident.id)

            if len(assignments) <= 1:
                raise ValueError(
                    "Нельзя снять последнего исполнителя "
                    "с инцидента в работе"
                )

        self.session.delete(assignment)
        self.session.flush()