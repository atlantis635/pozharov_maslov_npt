from sqlalchemy.orm import Session

from incident_system.db.connection import engine
from incident_system.db.models import User


def get_best_engineer(
    session: Session,
    equipment_id: int,
) -> User | None:
    engineers = (
        session.query(User)
        .filter(User.role == "engineer")
        .all()
    )

    best_engineer = None
    max_repair_count = 0

    for engineer in engineers:
        repair_count = 0

        for assignment in engineer.assignments:
            incident = assignment.incident

            if (
                incident.equipment_id == equipment_id
                and incident.status == "resolved"
            ):
                repair_count += 1

        if repair_count > max_repair_count:
            max_repair_count = repair_count
            best_engineer = engineer

    return best_engineer


def main():
    with Session(engine) as session:
        engineer = get_best_engineer(
            session=session,
            equipment_id=1,
        )

        if engineer is None:
            print("Нет инженеров с завершёнными ремонтами")
        else:
            print("Лучший инженер:", engineer.full_name)


if __name__ == "__main__":
    main()