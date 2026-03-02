from datetime import datetime
from pydantic import BaseModel, Field

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)

class TaskUpdateStatus(BaseModel):
    status: str = Field(pattern="^(open|closed)$")

class TaskOut(BaseModel):
    id: int
    title: str
    status: str
    owner_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
