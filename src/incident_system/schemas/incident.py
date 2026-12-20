from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


Category = Literal[
    "equipment_failure",
    "parameter_deviation",
    "communication_loss",
    "quality_deviation",
    "safety_risk",
    "other",
]
Impact = Literal["minor", "degraded", "stopped"]
Priority = Literal["low", "medium", "high", "critical"]
Status = Literal["new", "in_progress", "resolved", "closed", "cancelled"]


class IncidentCreate(BaseModel):
    number: str = Field(min_length=1, max_length=30)
    equipment_id: int
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1)
    category: Category
    impact: Impact
    priority: Priority
    priority_reason: str = Field(min_length=1)
    detected_at: datetime


class IncidentUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1)


class IncidentStatusUpdate(BaseModel):
    status: Status
    root_cause: str | None = None
    resolution: str | None = None

    @model_validator(mode="after")
    def validate_resolution(self):
        if self.status == "resolved":
            if not self.root_cause or not self.resolution:
                raise ValueError(
                    "Для статуса resolved нужны причина и результат"
                )

        return self


class IncidentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    number: str
    equipment_id: int
    author_id: int
    title: str
    description: str
    category: Category
    impact: Impact
    status: Status
    priority: Priority
    priority_reason: str
    root_cause: str | None
    resolution: str | None
    detected_at: datetime
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None
    closed_at: datetime | None
