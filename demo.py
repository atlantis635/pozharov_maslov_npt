from datetime import datetime, timezone

from sqlalchemy.orm import Session
from sqlalchemy import select, func

from incident_system.db.connection import engine
from incident_system.repositories.user_repo import UserRepository
from incident_system.repositories.equipment_repo import EquipmentRepository
from incident_system.repositories.incident_repo import IncidentRepository
from incident_system.repositories.incident_assignee_repo import IncidentAssigneeRepository
from incident_system.repositories.comment_repo import CommentRepository
from incident_system.db.models import *


def main():
    with Session(engine) as session:
        users = UserRepository(session)
        equipment = EquipmentRepository(session)
        incidents = IncidentRepository(session)
        assignees = IncidentAssigneeRepository(session)
        comments = CommentRepository(session)

        # ==================== НАЧАЛЬНЫЕ ДАННЫЕ ====================

        operator = users.get_by_email("operator@example.com")
        engineer1 = users.get_by_email("engineer1@example.com")
        engineer2 = users.get_by_email("engineer2@example.com")
        pump = equipment.get_by_inventory_number("Н-101")
        #incident = incidents.get_by_number("INC-003")

        #==================== СОЗДАНИЕ ИНЦИДЕНТА ====================

        incident = incidents.create(
            number="INC-025",
            equipment_id=pump.id,
            author_id=operator.id,
            title="Останов насоса Н-101",
            description="Насос остановился во время работы",
            category="equipment_failure",
            impact="stopped",
            priority="critical",
            priority_reason="Останов оборудования критичности 3",
            detected_at=datetime.now(timezone.utc),
        )


        print("Создан инцидент:",vars(incident))
        print("Создан инцидент:", incident.number)
        print("Название:", incident.title)

        # ==================== НАЗНАЧЕНИЕ ИНЖЕНЕРОВ ====================

        assignment1 = assignees.create(
            incident_id=incident.id,
            user_id=engineer1.id,
            is_lead=True,
        )

        print("Назначен основной исполнитель:", assignment1.user.full_name)

        # assignment2 = assignees.create(
        #     incident_id=incident.id,
        #     user_id=engineer2.id,
        # )

        #print("Назначен соисполнитель:", assignment2.user.full_name)

        # ==================== РЕДАКТИРОВАНИЕ ИНЦИДЕНТА ====================

        incidents.update(
            incident=incident,
            title="Останов насоса подачи воды Н-101",
            description="Насос остановился. Требуется диагностика двигателя.",
        )

        print("\nИнцидент изменён:")
        print("Название:", incident.title)
        print("Описание:", incident.description)

        # ==================== СОЗДАНИЕ КОММЕНТАРИЯ ====================

        comment = comments.create(
            incident_id=incident.id,
            author_id=engineer1.id,
            body="Требуется проверка оборудования",
        )

        print("\nСоздан комментарий:", comment.id, comment.body)

        # ==================== ИЗМЕНЕНИЕ КОММЕНТАРИЯ ====================

        comments.update(
            comment=comment,
            body="Требуется проверка питания и состояния двигателя",
        )

        print("Комментарий изменён:", comment.body)

        # ==================== УДАЛЕНИЕ КОММЕНТАРИЯ ====================

        temporary_comment = comments.create(
            incident_id=incident.id,
            author_id=engineer2.id,
            body="Временный комментарий для проверки удаления",
        )

        print(
            "\nСоздан временный комментарий:",
            temporary_comment.id,
            temporary_comment.body,
        )

        temporary_comment_id = temporary_comment.id

        comments.delete(temporary_comment)

        print(
            "Временный комментарий удалён:",
            comments.get_by_id(temporary_comment_id) is None,
        )
        
   

        incidents.update_status(incident,"resolved",)

    

        # ==================== СОХРАНЕНИЕ ====================

        session.commit()

        print("\nВсе изменения сохранены в БД")

        # ==================== ПРОСМОТР ИНЦИДЕНТА ====================

        print("\nКарточка инцидента:")
        print("Номер:", incident.number)
        print("Название:", incident.title)
        print("Описание:", incident.description)
        print("Автор:", incident.author.full_name)
        print("Оборудование:", incident.equipment.name)
        print("Статус:", incident.status)
        print("Приоритет:", incident.priority)

        # ==================== ПРОСМОТР ИСПОЛНИТЕЛЕЙ ====================

        print("\nИсполнители:")

        for assignment in assignees.list_by_incident(incident.id):
            print(
                assignment.user.full_name,
                "| Основной:",
                assignment.is_lead,
            )

        # ==================== ПРОСМОТР КОММЕНТАРИЕВ ====================

        print("\nКомментарии:")

        for item in comments.list_by_incident(incident.id):
            print(item.author.full_name, ":", item.body)

        # ==================== ФИЛЬТРАЦИЯ ИНЦИДЕНТОВ ====================

        print("\nНовые инциденты по насосу Н-101:")

        for item in incidents.list_all(
            status="new",
            equipment_id=pump.id,
        ):
            print(item.number, ":", item.title)


    # engineer_counts = (select( User.id.label("engineer_id"), User.full_name.label("engineer_name"), func.count(Incident.id).label("repair_count"),)
    # .join(IncidentAssignee,
    #       IncidentAssignee.user_id == User.id,
    #       )
    # .join(
    #     Incident,
    #     Incident.id == IncidentAssignee.incident_id,
    # )
    # .where(
    #     Incident.equipment_id == "1",
    #     Incident.status == "resolved",
    # )
    # .group_by(User.id,User.full_name)
    # .subquery()
    # )
    
    # max_count = select(func.max(engineer_counts.c.repair_count)).scalar_subquery()


    # statement = (select(engineer_counts.c.engineer_name,
    #                    engineer_counts.c.repair_count,)
    # .where(engineer_counts.c.repair_count == max_count)
    # )


    # engineer_counts = (session.query(User.id.label("engineer_id"), User.full_name.label("engineer_name"), func.count(Incident.id).label("repair_count"))
    # .filter(
    #     User.id == IncidentAssignee.user_id,
    #     Incident.id == IncidentAssignee.incident_id,
    #     Incident.equipment_id == 1,
    #     Incident.status == "resolved",
    # )
    # .group_by(User.id, User.full_name).order_by(func.count(Incident.id).desc()).first()
    # )

    # Чтобы у сущности менялось состояние без group_by и order_by.

    
    # print(engineer_counts.engineer_name, engineer_counts.repair_count)

                  
    #result = session.execute(statement).all()

    #print(result)
       



if __name__ == "__main__":
    main()
