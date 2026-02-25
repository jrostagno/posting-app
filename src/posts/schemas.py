from datetime import datetime
from pydantic import BaseModel, ConfigDict


class PostCreate(BaseModel):
    title: str
    content: str
    author_name: str


class PostUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    author_name: str | None = None


class PostResponse(BaseModel):
    id: int
    title: str
    content: str
    author_name: str
    author_id: int
    created_at: datetime
    updated_at: datetime | None = None
    model_config = ConfigDict(from_attributes=True)
