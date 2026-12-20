from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from incident_system.db.models import User
from incident_system.dependencies import (
    get_current_user,
    get_session,
    require_operator,
)
from incident_system.repositories.equipment_repo import EquipmentRepository
from incident_system.schemas import (
    EquipmentCreate,
    EquipmentOut,
    EquipmentUpdate,
)


router = APIRouter(prefix="/equipment", tags=["Оборудование"])


@router.get("/", response_model=list[EquipmentOut])
def list_equipment(
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    return EquipmentRepository(session).list_all()


@router.get("/{equipment_id}", response_model=EquipmentOut)
def get_equipment(
    equipment_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    item = EquipmentRepository(session).get_by_id(equipment_id)

    if item is None:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")

    return item


@router.post(
    "/",
    response_model=EquipmentOut,
    status_code=status.HTTP_201_CREATED,
)
def create_equipment(
    data: EquipmentCreate,
    session: Session = Depends(get_session),
    _: User = Depends(require_operator),
):
    item = EquipmentRepository(session).create(**data.model_dump())

    session.commit()
    session.refresh(item)

    return item


@router.put("/{equipment_id}", response_model=EquipmentOut)
def update_equipment(
    equipment_id: int,
    data: EquipmentUpdate,
    session: Session = Depends(get_session),
    _: User = Depends(require_operator),
):
    repository = EquipmentRepository(session)
    item = repository.get_by_id(equipment_id)

    if item is None:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")

    item = repository.update(item, **data.model_dump())

    session.commit()
    session.refresh(item)

    return item


@router.delete("/{equipment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_equipment(
    equipment_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(require_operator),
):
    repository = EquipmentRepository(session)
    item = repository.get_by_id(equipment_id)

    if item is None:
        raise HTTPException(status_code=404, detail="Оборудование не найдено")

    repository.delete(item)
    session.commit()
