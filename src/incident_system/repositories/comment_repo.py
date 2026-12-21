from sqlalchemy import select
from sqlalchemy.orm import Session

from incident_system.db.models import Comment, Incident, User


class CommentRepository:
    def __init__(self, session: Session):
        self.session = session

    # Создание комментария.
    def create(
        self,
        incident_id: int,
        author_id: int,
        body: str,
    ) -> Comment:
        body = body.strip()

        if not body:
            raise ValueError("Комментарий не может быть пустым")

        incident = self.session.get(Incident, incident_id)

        if incident is None:
            raise ValueError("Инцидент не найден")

        if incident.status in ("closed", "cancelled"):
            raise ValueError(
                "Нельзя добавлять комментарии к закрытому "
                "или отменённому инциденту"
            )

        author = self.session.get(User, author_id)

        if author is None:
            raise ValueError("Пользователь не найден")

        if not author.is_active:
            raise ValueError("Пользователь неактивен")

        comment = Comment(
            incident_id=incident_id,
            author_id=author_id,
            body=body,
        )

        self.session.add(comment)
        self.session.flush()

        return comment

    # Поиск комментария по идентификатору.
    def get_by_id(self, comment_id: int) -> Comment | None:
        return self.session.get(Comment, comment_id)

    # Получение комментариев к инциденту.
    def list_by_incident(self, incident_id: int) -> list[Comment]:
        statement = (
            select(Comment)
            .where(Comment.incident_id == incident_id)
            .order_by(Comment.created_at, Comment.id)
        )

        return list(self.session.scalars(statement))

    # Изменение текста комментария.
    def update(self, comment: Comment, body: str) -> Comment:
        body = body.strip()

        if not body:
            raise ValueError("Комментарий не может быть пустым")

        if comment.incident.status in ("closed", "cancelled"):
            raise ValueError(
                "Нельзя изменять комментарии закрытого "
                "или отменённого инцидента"
            )

        comment.body = body

        self.session.flush()

        return comment

    # Удаление комментария.
    def delete(self, comment: Comment) -> None:
        if comment.incident.status in ("closed", "cancelled"):
            raise ValueError(
                "Нельзя удалять комментарии закрытого "
                "или отменённого инцидента"
            )

        self.session.delete(comment)
        self.session.flush()