from pydantic import BaseModel, constr, EmailStr, Field, validator
from typing import Optional

Username = constr(strip_whitespace=True, min_length=3, max_length=50, regex=r"^[A-Za-z0-9_.-]+$")

class UserCreate(BaseModel):
    username: Username
    email: EmailStr

class UserOut(BaseModel):
    id: int
    username: str
    email: str

    class Config:
        orm_mode = True