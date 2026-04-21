from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base, SessionLocal
from models import User, Category, SubCategory
from routers import expenses, subcategories, users, categories


def seed_data():
    db = SessionLocal()
    try:
        if db.query(User).count() == 0:
            db.add_all(
                [
                    User(name="Anusha"),
                    User(name="Kshitij"),
                ]
            )
            db.commit()

        if db.query(Category).count() == 0:
            food = Category(name="Food")
            travel = Category(name="Travel")
            home = Category(name="Home")

            db.add_all([food, travel, home])
            db.commit()

            db.add_all(
                [
                    SubCategory(name="Swiggy", category_id=food.id),
                    SubCategory(name="Zomato", category_id=food.id),
                    SubCategory(name="Uber", category_id=travel.id),
                    SubCategory(name="Ola", category_id=travel.id),
                    SubCategory(name="Rent", category_id=home.id),
                    SubCategory(name="Maid", category_id=home.id),
                ]
            )
        db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_data()
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(expenses.router)
app.include_router(subcategories.router)
app.include_router(users.router)
app.include_router(categories.router)


@app.get("/")
def home():
    return {"message": "Expense App Running"}
