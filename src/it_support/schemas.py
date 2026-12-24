from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from it_support.models import Category, Priority, TicketStatus


class TicketCreate(BaseModel):
    requester_id: int
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(min_length=3, max_length=2000)


class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    requester_id: int
    title: str
    description: str
    category: Category
    priority: Priority
    status: TicketStatus
    assigned_to: int | None
    created_at: datetime
    updated_at: datetime


class TicketStatusUpdate(BaseModel):
    status: TicketStatus
