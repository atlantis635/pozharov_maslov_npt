from sqlalchemy import select
from sqlalchemy.orm import Session

from incident_system.db.models import Equipment


class EquipmentRepository:
    def __init__(self, session: Session):
        self.session = session

    # Создание оборудования.
    def create(
        self,
        inventory_number: str,
        name: str,
        equipment_type: str,
        location: str,
        criticality: int,
    ) -> Equipment:
        if criticality not in (1, 2, 3):
            raise ValueError("Критичность должна быть от 1 до 3")

        if self.get_by_inventory_number(inventory_number) is not None:
            raise ValueError(
                "Оборудование с таким инвентарным номером уже существует"
            )

        equipment = Equipment(
            inventory_number=inventory_number,
            name=name,
            equipment_type=equipment_type,
            location=location,
            criticality=criticality,
        )

        self.session.add(equipment)
        self.session.flush()

        return equipment

    # Поиск по идентификатору.
    def get_by_id(self, equipment_id: int) -> Equipment | None:
        return self.session.get(Equipment, equipment_id)

    # Поиск по инвентарному номеру.
    def get_by_inventory_number(
        self,
        inventory_number: str,
    ) -> Equipment | None:
        statement = select(Equipment).where(
            Equipment.inventory_number == inventory_number
        )

        return self.session.scalar(statement)

    # Получение всего оборудования.
    def list_all(self) -> list[Equipment]:
        statement = select(Equipment).order_by(Equipment.id)

        return list(self.session.scalars(statement))

    # Изменение оборудования.
    def update(
        self,
        equipment: Equipment,
        name: str,
        equipment_type: str,
        location: str,
        criticality: int,
        is_active: bool,
    ) -> Equipment:
        if criticality not in (1, 2, 3):
            raise ValueError("Критичность должна быть от 1 до 3")

        equipment.name = name
        equipment.equipment_type = equipment_type
        equipment.location = location
        equipment.criticality = criticality
        equipment.is_active = is_active

        self.session.flush()

        return equipment

    # Изменение признака эксплуатации.
    def set_active(
        self,
        equipment: Equipment,
        is_active: bool,
    ) -> Equipment:
        equipment.is_active = is_active

        self.session.flush()

        return equipment

    # Удаление оборудования.
    def delete(self, equipment: Equipment) -> None:
        self.session.delete(equipment)
        self.session.flush()
