from pydantic import BaseModel, EmailStr, Field
from enum import Enum
from uuid import UUID
from datetime import datetime
import re

class Role(str, Enum):
    admin = "admin"
    staff = "staff"

class UserCreate(BaseModel):
    username: str = Field(..., min_length=6, max_length=15, pattern="^[a-z0-9]+$")
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=20)
    role: Role

    @classmethod
    def validate_password(cls, v: str):
        pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@])[A-Za-z\d!@]{8,20}$'
        if not re.match(pattern, v):
            raise ValueError("Password harus punya huruf besar, kecil, angka, dan !/@")
        return v

class UserResponse(BaseModel):
    id: UUID
    username: str
    email: EmailStr
    role: Role
    created_at: datetime
    updated_at: datetime
