from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from . import models, schemas, crud
from .database import engine, get_db

# Create tables (for demo; in real — alembic)
models.Base = models  # placeholder
from .database import Base
Base.metadata.create_all(bind=engine)

app = FastAPI(title="PR4 — Safe DAL example")

@app.post("/users/", response_model=schemas.UserOut)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = crud.get_user_by_username(db, user.username)
    if existing:
        raise HTTPException(status_code=400, detail="username exists")
    return crud.create_user(db, user)
@app.get("/users/", response_model=list[schemas.UserOut])
def read_users(order_by: str | None = Query(None, description="Order by field", example="username"), limit: int = Query(100, ge=1, le=1000), db: Session = Depends(get_db)):
    try:
        return crud.list_users(db, order_by=order_by, limit=limit)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/users/{username}", response_model=schemas.UserOut)
def read_user(username: str, db: Session = Depends(get_db)):
    user = crud.get_user_by_username(db, username)
    if not user:
        raise HTTPException(status_code=404, detail="user not found")
    return user