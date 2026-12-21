from sqlalchemy import select
from sqlalchemy.orm import Session

from incident_system.db.models import User


class UserRepository:
    def __init__(self, session: Session):
        self.session = session

    # Создание пользователя.
    def create(
        self,
        email: str,
        password_hash: str,
        full_name: str,
        role: str,
    ) -> User:
        if role not in ("operator", "engineer"):
            raise ValueError("Недопустимая роль пользователя")

        if self.get_by_email(email) is not None:
            raise ValueError("Пользователь с таким email уже существует")

        user = User(
            email=email,
            password_hash=password_hash,
            full_name=full_name,
            role=role,
        )

        self.session.add(user)
        self.session.flush()

        return user

    # Поиск пользователя по идентификатору.
    def get_by_id(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    # Поиск пользователя по email.
    def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email)

        return self.session.scalar(statement)

    # Получение всех пользователей.
    def list_all(self) -> list[User]:
        statement = select(User).order_by(User.id)

        return list(self.session.scalars(statement))

    # Изменение ФИО пользователя.
    def update_full_name(self, user: User, full_name: str) -> User:
        user.full_name = full_name

        self.session.flush()

        return user
    

    # Удаление пользователя.
    def delete(self, user: User) -> None:
        self.session.delete(user)
        self.session.flush()