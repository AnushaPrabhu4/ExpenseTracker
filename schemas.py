from typing import Literal
from pydantic import BaseModel, field_validator


class ExpenseCreate(BaseModel):
    amount: float
    paid_by: int
    category_id: int
    subcategory_id: int
    split_type: Literal["EQUAL", "FULL"]

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, v):
        if v is None or v <= 0:
            raise ValueError("Amount must be greater than 0")
        return v
