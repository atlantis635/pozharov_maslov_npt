from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from incident_system.db.models import User
from incident_system.dependencies import (
    get_current_user,
    get_session,
    require_operator,
)
from incident_system.repositories.user_repo import UserRepository
from incident_system.schemas import UserOut, UserUpdate


router = APIRouter(prefix="/users", tags=["Пользователи"])


@router.get("/me", response_model=UserOut)
def get_me(
    current_user: User = Depends(get_current_user),
):
    return current_user


@router.put("/me", response_model=UserOut)
def update_me(
    data: UserUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    users = UserRepository(session)
    user = users.update_full_name(current_user, data.full_name)

    session.commit()
    session.refresh(user)

    return user


@router.get("/", response_model=list[UserOut])
def list_users(
    session: Session = Depends(get_session),
    _: User = Depends(require_operator),
):
    return UserRepository(session).list_all()
