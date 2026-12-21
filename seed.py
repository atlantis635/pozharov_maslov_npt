from sqlalchemy.orm import Session

from incident_system.db.connection import engine
from incident_system.repositories.user_repo import UserRepository
from incident_system.repositories.equipment_repo import EquipmentRepository
from incident_system.security import hash_password


def main():
    with Session(engine) as session:
        users = UserRepository(session)
        equipment_repo = EquipmentRepository(session)

        # ==================== ПОЛЬЗОВАТЕЛИ ====================

        user_data = [
            (
                "operator@example.com",
                "Иван Петров",
                "operator",
                "operator123",
            ),
            (
                "engineer1@example.com",
                "Иван Смирнов",
                "engineer",
                "engineer123",
            ),
            (
                "engineer2@example.com",
                "Сергей Иванов",
                "engineer",
                "engineer123",
            ),
        ]

        for email, full_name, role, password in user_data:
            user = users.get_by_email(email)

            if user is None:
                user = users.create(
                    email=email,
                    password_hash=hash_password(password),
                    full_name=full_name,
                    role=role,
                )

        # ==================== ОБОРУДОВАНИЕ ====================

        equipment_data = [
            (
                "Н-101",
                "Насос подачи воды",
                "Насос",
                "Насосная станция №1",
                3,
            ),
            (
                "З-101",
                "Задвижка подачи воды",
                "Задвижка",
                "Насосная станция №1",
                2,
            ),
            (
                "К-101",
                "Контроллер насосной станции",
                "Контроллер",
                "Шкаф управления №1",
                3,
            ),
        ]

        for number, name, equipment_type, location, criticality in equipment_data:
            if equipment_repo.get_by_inventory_number(number) is None:
                equipment_repo.create(
                    inventory_number=number,
                    name=name,
                    equipment_type=equipment_type,
                    location=location,
                    criticality=criticality,
                )

        # Сохранение всех добавленных записей.
        session.commit()

        # ==================== ПРОВЕРКА РЕЗУЛЬТАТА ====================

        print("Пользователи:")

        for user in users.list_all():
            print(
                f"{user.id}: {user.full_name} | "
                f"{user.email} | {user.role}"
            )

        print("\nОборудование:")

        for item in equipment_repo.list_all():
            print(
                f"{item.id}: {item.inventory_number} | "
                f"{item.name} | критичность: {item.criticality}"
            )

        print("\nЗаполнение базы завершено")


if __name__ == "__main__":
    main()
