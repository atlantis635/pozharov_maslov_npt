from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from incident_system.dependencies import get_session
from incident_system.repositories.user_repo import UserRepository
from incident_system.schemas import LoginIn, RegisterIn, TokenOut, UserOut
from incident_system.security import (
    create_access_token,
    hash_password,
    verify_password,
)


router = APIRouter(tags=["Аутентификация"])


@router.post(
    "/register",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
)
def register(
    data: RegisterIn,
    session: Session = Depends(get_session),
):
    users = UserRepository(session)

    user = users.create(
        email=data.email.lower(),
        password_hash=hash_password(data.password),
        full_name=data.full_name,
        role=data.role,
    )

    session.commit()
    session.refresh(user)

    return user


@router.post("/login", response_model=TokenOut)
def login(
    data: LoginIn,
    session: Session = Depends(get_session),
):
    users = UserRepository(session)
    user = users.get_by_email(data.email.lower())

    if user is None or not verify_password(
        data.password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Пользователь неактивен",
        )

    return TokenOut(
        access_token=create_access_token(user.id),
    )
