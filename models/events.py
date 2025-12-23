from beanie import Document
from pydantic import BaseModel
from typing import List, Optional


class Event(Document):
    title: str
    image: str
    description: str
    tags: List[str]
    location: str
    user_id: Optional[str] = None

    class Settings:
        name = "events"

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Заголовок",
                "image": "Фото, если нужно",
                "description": "Описание",
                "tags": ["Тэги"],
                "location": "Место проведения",
                "user_id": "user_id"
            }
        }


class EventUpdate(BaseModel):
    title: Optional[str] = None
    image: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[List[str]] = None
    location: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Новый заголовок",
                "image": "Новое фото",
                "description": "Новое описание",
                "tags": ["Новые", "теги"],
                "location": "Новое место"
            }
        }