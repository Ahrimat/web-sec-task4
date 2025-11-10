from sqlalchemy.orm import Session
from sqlalchemy import text
from . import models, schemas
from typing import List, Optional

# Белый список для сортировки/поля: ключевой при динамических идентификаторах
ALLOWED_ORDER_FIELDS = {"id", "username", "email"}

def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    db_user = models.User(username=user.username, email=user.email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    # Используем ORM фильтр (параметризуется автоматически)
    return db.query(models.User).filter(models.User.username == username).first()

def list_users(db: Session, order_by: Optional[str] = None, limit: int = 100) -> List[models.User]:
    q = db.query(models.User)
    if order_by:
        # Динамический идентификатор — применяем белый список
        if order_by not in ALLOWED_ORDER_FIELDS:
            raise ValueError("invalid order_by field")
        # безопасно: атрибут берём по проверенному имени
        q = q.order_by(getattr(models.User, order_by))
    return q.limit(limit).all()

def search_users_by_prefix(db: Session, prefix: str) -> List[models.User]:
    # Use bindparam via text() to avoid concatenation
    stmt = text("SELECT * FROM users WHERE username LIKE :pfx")
    param = {"pfx": f"{prefix}%"}
    rows = db.execute(stmt, param).fetchall()
    # map rows to model objects if necessary
    return [models.User(id=r.id, username=r.username, email=r.email) for r in rows]
