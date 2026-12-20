from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AssigneeCreate(BaseModel):
    user_id: int
    is_lead: bool = False


class AssigneeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    incident_id: int
    user_id: int
    is_lead: bool
    assigned_at: datetime
