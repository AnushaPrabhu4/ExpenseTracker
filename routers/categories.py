from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Category
from pydantic import BaseModel

router = APIRouter()

@router.get("/categories")
def get_categories(db: Session = Depends(get_db)):
    categories = db.query(Category).all()

    return [
        {"id": c.id, "name": c.name}
        for c in categories
    ]


class CategoryCreate(BaseModel):
    name: str

@router.post("/categories")
def create_category(data: CategoryCreate, db: Session = Depends(get_db)):
    
    existing = db.query(Category).filter_by(name=data.name).first()

    if existing:
        return {"id": existing.id, "name": existing.name, "message": "Category already exists"}

    category = Category(name=data.name)
    db.add(category)
    db.commit()
    db.refresh(category)

    return {"id": category.id, "name": category.name}
