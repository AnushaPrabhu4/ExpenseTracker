from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)


class SubCategory(Base):
    __tablename__ = "subcategories"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    category_id = Column(Integer, ForeignKey("categories.id"))

    usage_count = Column(Integer, default=0)  # global popularity


class UserSubCategoryUsage(Base):
    __tablename__ = "user_subcategory_usage"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    subcategory_id = Column(Integer, ForeignKey("subcategories.id"))

    usage_count = Column(Integer, default=0)


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True)

    amount = Column(Float)
    paid_by = Column(Integer, ForeignKey("users.id"))

    category_id = Column(Integer, ForeignKey("categories.id"))
    subcategory_id = Column(Integer, ForeignKey("subcategories.id"))

    split_type = Column(String)  # "EQUAL" or "FULL"

    created_at = Column(DateTime, default=datetime.utcnow)
