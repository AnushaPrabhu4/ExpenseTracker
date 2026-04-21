from typing import Literal

from pydantic import BaseModel


class ExpenseCreate(BaseModel):
    amount: float
    paid_by: int
    category_id: int
    subcategory_id: int
    split_type: Literal["EQUAL", "FULL"]
