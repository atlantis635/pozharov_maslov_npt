from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    role: Literal["operator", "engineer"]
    is_active: bool
    created_at: datetime


class UserUpdate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
