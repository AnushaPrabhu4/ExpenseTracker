from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from models import SubCategory, UserSubCategoryUsage
from database import get_db
from pydantic import BaseModel

router = APIRouter()

@router.get("/subcategories/search")
def search_subcategories(
    q: str,
    user_id: int = Query(...),
    db: Session = Depends(get_db)
):
    # 1. find matching subcategories
    results = db.query(SubCategory).filter(
        SubCategory.name.ilike(f"%{q}%")
    ).all()

    enriched = []

    for sub in results:
        # 2. get user usage
        usage = db.query(UserSubCategoryUsage).filter_by(
            user_id=user_id,
            subcategory_id=sub.id
        ).first()

        score = 0

        # 3. scoring logic
        if usage:
            score += usage.usage_count * 2   # user preference weight

        score += sub.usage_count           # global weight

        enriched.append({
            "id": sub.id,
            "name": sub.name,
            "score": score
        })

    # 4. sort by score descending
    enriched.sort(key=lambda x: x["score"], reverse=True)

    return enriched

@router.get("/subcategories/suggestions")
def get_suggestions(user_id: int, db: Session = Depends(get_db)):

    # join user usage + subcategory
    usages = db.query(UserSubCategoryUsage).filter_by(
        user_id=user_id
    ).all()

    results = []

    for u in usages:
        sub = db.get(SubCategory, u.subcategory_id)

        results.append({
            "id": sub.id,
            "name": sub.name,
            "score": u.usage_count
        })

    # sort by usage
    results.sort(key=lambda x: x["score"], reverse=True)

    return results[:5]   # top 5


class SubCategoryCreate(BaseModel):
    name: str
    category_id: int


@router.post("/subcategories")
def create_subcategory(data: SubCategoryCreate, db: Session = Depends(get_db)):
    
    existing = db.query(SubCategory).filter_by(
        name=data.name,
        category_id=data.category_id
    ).first()

    if existing:
        return {
            "id": existing.id,
            "name": existing.name,
            "message": "Subcategory already exists"
        }

    sub = SubCategory(
        name=data.name,
        category_id=data.category_id
    )

    db.add(sub)
    db.commit()
    db.refresh(sub)

    return {"id": sub.id, "name": sub.name}

@router.get("/subcategories/{category_id}")
def get_subcategories_by_category(
    category_id: int,
    db: Session = Depends(get_db)
):
    subs = db.query(SubCategory).filter(
        SubCategory.category_id == category_id
    ).all()

    return [
        {"id": s.id, "name": s.name}
        for s in subs
    ]
