from pydantic import BaseModel, ConfigDict, Field


class EquipmentCreate(BaseModel):
    inventory_number: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=150)
    equipment_type: str = Field(min_length=1, max_length=100)
    location: str = Field(min_length=1, max_length=150)
    criticality: int = Field(ge=1, le=3)


class EquipmentUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    equipment_type: str = Field(min_length=1, max_length=100)
    location: str = Field(min_length=1, max_length=150)
    criticality: int = Field(ge=1, le=3)
    is_active: bool


class EquipmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    inventory_number: str
    name: str
    equipment_type: str
    location: str
    criticality: int
    is_active: bool
