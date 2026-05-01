from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models, schemas
from auth import hash_password, verify_password, create_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt

security = HTTPBearer()

SECRET_KEY = "secret123"
ALGORITHM = "HS256"

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# VERY IMPORTANT 👇
app = FastAPI()
@app.get("/")
def root():
    return {"message": "API WORKING"}
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

models.Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def home():
    return {"message": "Backend running"}

@app.post("/signup")
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = models.User(
        email=user.email,
        password=hash_password(user.password),
        role=user.role
    )
    db.add(db_user)
    db.commit()
    return {"msg": "User created"}

@app.post("/login")
def login(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()

    if not db_user or not verify_password(user.password, db_user.password):
        raise HTTPException(400, "Invalid credentials")

    token = create_token({"id": db_user.id, "role": db_user.role})
    return {"token": token}

@app.post("/tasks")
def create_task(
    task: schemas.TaskCreate,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user)
):
    if not task.title.strip():
        raise HTTPException(status_code=400, detail="Task cannot be empty")
    new_task = models.Task(title=task.title, status="todo", user_id=user["id"])
    db.add(new_task)
    db.commit()
    return {"msg": "Task created"}

@app.get("/tasks")
def get_tasks(
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user)
):
    # show only current user's tasks
    return db.query(models.Task).filter(models.Task.user_id == user["id"]).all()

@app.put("/task/{task_id}")
def update_task(
    task_id: int,
    status: str,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user)
):
    if not status:
        raise HTTPException(400, "Status required")

    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.user_id == user["id"]   # ensure ownership
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.status = status
    db.commit()
    return {"msg": "Updated"}