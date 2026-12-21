from collections.abc import Generator

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from incident_system.db.connection import engine
from incident_system.db.models import User
from incident_system.repositories.user_repo import UserRepository
from incident_system.security import get_user_id_from_token


bearer_scheme = HTTPBearer()


def get_session() -> Generator[Session, None, None]:
    #print("!!!!!!!! " + name)
    with Session(engine) as session:
        yield session
        session.close()


def get_user_repository(
    session: Session = Depends(get_session),
) -> UserRepository:
    return UserRepository(session)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    users: UserRepository = Depends(get_user_repository),
) -> User:
    try:
        user_id = get_user_id_from_token(credentials.credentials)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Недействительный или просроченный токен",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = users.get_by_id(user_id)

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Пользователь не найден или неактивен",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


def require_operator(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.role != "operator":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Операция доступна только оператору",
        )

    return current_user
