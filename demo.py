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


        operator = users.get_by_email("operator@example.com")
        engineer1 = users.get_by_email("engineer1@example.com")
        engineer2 = users.get_by_email("engineer2@example.com")
        pump = equipment.get_by_inventory_number("Н-101")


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


        assignment1 = assignees.create(
            incident_id=incident.id,
            user_id=engineer1.id,
            is_lead=True,
        )

        print("Назначен основной исполнитель:", assignment1.user.full_name)




        incidents.update(
            incident=incident,
            title="Останов насоса подачи воды Н-101",
            description="Насос остановился. Требуется диагностика двигателя.",
        )

        print("\nИнцидент изменён:")
        print("Название:", incident.title)
        print("Описание:", incident.description)


        comment = comments.create(
            incident_id=incident.id,
            author_id=engineer1.id,
            body="Требуется проверка оборудования",
        )

        print("\nСоздан комментарий:", comment.id, comment.body)


        comments.update(
            comment=comment,
            body="Требуется проверка питания и состояния двигателя",
        )

        print("Комментарий изменён:", comment.body)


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

    


        session.commit()

        print("\nВсе изменения сохранены в БД")


        print("\nКарточка инцидента:")
        print("Номер:", incident.number)
        print("Название:", incident.title)
        print("Описание:", incident.description)
        print("Автор:", incident.author.full_name)
        print("Оборудование:", incident.equipment.name)
        print("Статус:", incident.status)
        print("Приоритет:", incident.priority)


        print("\nИсполнители:")

        for assignment in assignees.list_by_incident(incident.id):
            print(
                assignment.user.full_name,
                "| Основной:",
                assignment.is_lead,
            )


        print("\nКомментарии:")

        for item in comments.list_by_incident(incident.id):
            print(item.author.full_name, ":", item.body)


        print("\nНовые инциденты по насосу Н-101:")

        for item in incidents.list_all(
            status="new",
            equipment_id=pump.id,
        ):
            print(item.number, ":", item.title)


    






    

                  

       



if __name__ == "__main__":
    main()
