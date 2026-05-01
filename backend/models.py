from sqlalchemy import Column, Integer, String, ForeignKey
from database import Base   # ✅ VERY IMPORTANT

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True)
    password = Column(String)
    role = Column(String)

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True)
    title = Column(String)
    status = Column(String)
    user_id = Column(Integer, ForeignKey("users.id"))