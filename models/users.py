from beanie import Document
from pydantic import BaseModel, EmailStr
from typing import List


class User(Document):
    email: EmailStr
    password: str
    events: List[str] = []  # Список ID событий

    class Settings:
        name = "users"

    class Config:
        json_schema_extra = {
            "example": {
                "email": "example@mail.com",
                "password": "password123",
                "events": []
            }
        }


class UserSignIn(BaseModel):
    email: EmailStr
    password: str

    class Config:
        json_schema_extra = {
            "example": {
                "email": "example@mail.com",
                "password": "password123"
            }
        }


class UserSignUp(BaseModel):
    email: EmailStr
    password: str

    class Config:
        json_schema_extra = {
            "example": {
                "email": "example@mail.com",
                "password": "password123"
            }
        }