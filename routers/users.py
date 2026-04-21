from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import User
from pydantic import BaseModel

router = APIRouter()

@router.get("/users")
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()

    return [
        {"id": u.id, "name": u.name}
        for u in users
    ]


class UserCreate(BaseModel):
    name: str

@router.post("/users")
def create_user(data: UserCreate, db: Session = Depends(get_db)):
    
    existing = db.query(User).filter_by(name=data.name).first()

    if existing:
        return {"id": existing.id, "name": existing.name, "message": "User already exists"}

    user = User(name=data.name)
    db.add(user)
    db.commit()
    db.refresh(user)

    return {"id": user.id, "name": user.name}
