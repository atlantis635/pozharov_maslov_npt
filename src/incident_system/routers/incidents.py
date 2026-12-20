from datetime import datetime, timezone

import grpc
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from incident_system.db.models import User
from incident_system.dependencies import (
    get_current_user,
    get_session,
    require_operator,
)
from incident_system.repositories.comment_repo import CommentRepository
from incident_system.repositories.equipment_repo import EquipmentRepository
from incident_system.repositories.incident_assignee_repo import (
    IncidentAssigneeRepository,
)
from incident_system.repositories.incident_repo import IncidentRepository
from incident_system.grpc_priority.client import calculate_priority
from incident_system.notifications.publisher import publish_event
from incident_system.schemas import (
    AssigneeCreate,
    AssigneeOut,
    CommentCreate,
    CommentOut,
    CommentUpdate,
    IncidentCreate,
    IncidentOut,
    IncidentStatusUpdate,
    IncidentUpdate,
)


router = APIRouter(prefix="/incidents", tags=["Инциденты"])


def get_incident_or_404(
    incident_id: int,
    repository: IncidentRepository,
):
    incident = repository.get_by_id(incident_id)

    if incident is None:
        raise HTTPException(status_code=404, detail="Инцидент не найден")

    return incident


@router.get("/", response_model=list[IncidentOut])
def list_incidents(
    incident_status: str | None = None,
    equipment_id: int | None = None,
    category: str | None = None,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    return IncidentRepository(session).list_all(
        status=incident_status,
        equipment_id=equipment_id,
        category=category,
    )


@router.get("/{incident_id}", response_model=IncidentOut)
def get_incident(
    incident_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    return get_incident_or_404(
        incident_id,
        IncidentRepository(session),
    )


@router.post(
    "/",
    response_model=IncidentOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_incident(
    data: IncidentCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(require_operator),
):
    equipment = EquipmentRepository(session).get_by_id(data.equipment_id)

    if equipment is None:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")

    detected_at = data.detected_at

    if detected_at.tzinfo is None:
        detected_at = detected_at.replace(tzinfo=timezone.utc)

    minutes_since_detection = max(
        0,
        int(
            (
                datetime.now(timezone.utc)
                - detected_at.astimezone(timezone.utc)
            ).total_seconds()
            // 60
        ),
    )

    try:
        priority, explanation = calculate_priority(
            incident_category=data.category,
            equipment_criticality=equipment.criticality,
            impact=data.impact,
            minutes_since_detection=minutes_since_detection,
        )
    except grpc.RpcError as error:
        if error.code() == grpc.StatusCode.UNIMPLEMENTED:
            raise HTTPException(
                        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                        detail="Функция не определена",
                    )
        
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Сервис расчёта приоритета недоступен",
        )

    incident = IncidentRepository(session).create(
        author_id=current_user.id,
        priority=priority,
        priority_reason=explanation,
        **data.model_dump(),
    )

    session.commit()
    session.refresh(incident)

    await publish_event(
        {
            "event": "incident_created",
            "incident_id": incident.id,
            "number": incident.number,
            "title": incident.title,
            "priority": incident.priority,
        }
    )

    return incident


@router.put("/{incident_id}", response_model=IncidentOut)
def update_incident(
    incident_id: int,
    data: IncidentUpdate,
    session: Session = Depends(get_session),
    _: User = Depends(require_operator),
):
    repository = IncidentRepository(session)
    incident = get_incident_or_404(incident_id, repository)
    incident = repository.update(incident, **data.model_dump())

    session.commit()
    session.refresh(incident)

    return incident


@router.delete("/{incident_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_incident(
    incident_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(require_operator),
):
    repository = IncidentRepository(session)
    incident = get_incident_or_404(incident_id, repository)

    repository.delete(incident)
    session.commit()


@router.put("/{incident_id}/status", response_model=IncidentOut)
def update_incident_status(
    incident_id: int,
    data: IncidentStatusUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    incidents = IncidentRepository(session)
    assignees = IncidentAssigneeRepository(session)
    incident = get_incident_or_404(incident_id, incidents)

    if (
        current_user.role == "engineer"
        and assignees.get(incident_id, current_user.id) is None
    ):
        raise HTTPException(
            status_code=403,
            detail="Инженер не назначен на этот инцидент",
        )

    if data.status == "resolved":
        incident.root_cause = data.root_cause
        incident.resolution = data.resolution

    incident = incidents.update_status(incident, data.status)

    session.commit()
    session.refresh(incident)

    return incident


@router.get("/{incident_id}/assignees", response_model=list[AssigneeOut])
def list_assignees(
    incident_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    get_incident_or_404(incident_id, IncidentRepository(session))
    return IncidentAssigneeRepository(session).list_by_incident(incident_id)


@router.post(
    "/{incident_id}/assignees",
    response_model=AssigneeOut,
    status_code=status.HTTP_201_CREATED,
)
def add_assignee(
    incident_id: int,
    data: AssigneeCreate,
    session: Session = Depends(get_session),
    _: User = Depends(require_operator),
):
    assignment = IncidentAssigneeRepository(session).create(
        incident_id=incident_id,
        user_id=data.user_id,
        is_lead=data.is_lead,
    )

    session.commit()
    session.refresh(assignment)

    return assignment


@router.delete(
    "/{incident_id}/assignees/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_assignee(
    incident_id: int,
    user_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(require_operator),
):
    repository = IncidentAssigneeRepository(session)
    assignment = repository.get(incident_id, user_id)

    if assignment is None:
        raise HTTPException(status_code=404, detail="Назначение не найдено")

    repository.delete(assignment)
    session.commit()


@router.get("/{incident_id}/comments", response_model=list[CommentOut])
def list_comments(
    incident_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    get_incident_or_404(incident_id, IncidentRepository(session))
    return CommentRepository(session).list_by_incident(incident_id)


@router.post(
    "/{incident_id}/comments",
    response_model=CommentOut,
    status_code=status.HTTP_201_CREATED,
)
def create_comment(
    incident_id: int,
    data: CommentCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    comment = CommentRepository(session).create(
        incident_id=incident_id,
        author_id=current_user.id,
        body=data.body,
    )

    session.commit()
    session.refresh(comment)

    return comment


@router.put("/{incident_id}/comments/{comment_id}", response_model=CommentOut)
def update_comment(
    incident_id: int,
    comment_id: int,
    data: CommentUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    repository = CommentRepository(session)
    comment = repository.get_by_id(comment_id)

    if comment is None or comment.incident_id != incident_id:
        raise HTTPException(status_code=404, detail="Комментарий не найден")

    if comment.author_id != current_user.id and current_user.role != "operator":
        raise HTTPException(status_code=403, detail="Нельзя изменить чужой комментарий")

    comment = repository.update(comment, data.body)

    session.commit()
    session.refresh(comment)

    return comment


@router.delete(
    "/{incident_id}/comments/{comment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_comment(
    incident_id: int,
    comment_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    repository = CommentRepository(session)
    comment = repository.get_by_id(comment_id)

    if comment is None or comment.incident_id != incident_id:
        raise HTTPException(status_code=404, detail="Комментарий не найден")

    if comment.author_id != current_user.id and current_user.role != "operator":
        raise HTTPException(status_code=403, detail="Нельзя удалить чужой комментарий")

    repository.delete(comment)
    session.commit()
