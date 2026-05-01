from pydantic import BaseModel

class UserCreate(BaseModel):
    email: str
    password: str
    role: str

class TaskCreate(BaseModel):
    title: str
    user_id: int