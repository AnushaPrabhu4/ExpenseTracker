from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi import HTTPException

from database import get_db
from models import Expense, SubCategory, UserSubCategoryUsage, User, Category
from schemas import ExpenseCreate


router = APIRouter()


def calculate_balances(expenses, users):
    balances = {user.id: 0 for user in users}

    for e in expenses:
        paid_by = e.paid_by
        other_users = [u for u in users if u.id != paid_by]

        if e.split_type == "EQUAL":
            split_amount = e.amount / len(users)
            for u in other_users:
                balances[u.id] -= split_amount
                balances[paid_by] += split_amount
        else:
            for u in other_users:
                balances[u.id] -= e.amount
                balances[paid_by] += e.amount

    return balances


def simplify_settlements(balances):
    creditors = []
    debtors = []

    for user, amount in balances.items():
        if amount > 0:
            creditors.append([user, amount])
        elif amount < 0:
            debtors.append([user, -amount])

    settlements = []

    i, j = 0, 0

    while i < len(debtors) and j < len(creditors):
        debtor, debt = debtors[i]
        creditor, credit = creditors[j]

        amount = min(debt, credit)

        settlements.append(
            {
                "from": debtor,
                "to": creditor,
                "amount": round(amount, 2),
            }
        )

        debtors[i][1] -= amount
        creditors[j][1] -= amount

        if debtors[i][1] == 0:
            i += 1
        if creditors[j][1] == 0:
            j += 1

    return settlements

@router.post("/expenses")
def add_expense(expense: ExpenseCreate, db: Session = Depends(get_db)):

    # ✅ Validate user
    user = db.get(User, expense.paid_by)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid user")

    # ✅ Validate category
    category = db.get(Category, expense.category_id)
    if not category:
        raise HTTPException(status_code=400, detail="Invalid category")

    # ✅ Validate subcategory
    sub = db.get(SubCategory, expense.subcategory_id)
    if not sub:
        raise HTTPException(status_code=400, detail="Invalid subcategory")

    # ✅ Ensure subcategory belongs to category
    if sub.category_id != expense.category_id:
        raise HTTPException(status_code=400, detail="Subcategory does not belong to category")

    new_expense = Expense(
        amount=expense.amount,
        paid_by=expense.paid_by,
        category_id=expense.category_id,
        subcategory_id=expense.subcategory_id,
        split_type=expense.split_type,
    )

    db.add(new_expense)

    # update usage
    sub.usage_count += 1

    usage = (
        db.query(UserSubCategoryUsage)
        .filter_by(
            user_id=expense.paid_by,
            subcategory_id=expense.subcategory_id,
        )
        .first()
    )

    if not usage:
        usage = UserSubCategoryUsage(
            user_id=expense.paid_by,
            subcategory_id=expense.subcategory_id,
            usage_count=1,
        )
        db.add(usage)
    else:
        usage.usage_count += 1

    db.commit()
    db.refresh(new_expense)

    return {
        "message": "Expense added",
        "created_at": new_expense.created_at,
    }


@router.get("/expenses")
def get_expenses(db: Session = Depends(get_db)):
    expenses = db.query(Expense).all()
    users = {u.id: u.name for u in db.query(User).all()}
    categories = {c.id: c.name for c in db.query(Category).all()}
    subs = {s.id: s.name for s in db.query(SubCategory).all()}

    result = []

    for e in expenses:
        result.append(
            {
                "id": e.id,
                "user": users.get(e.paid_by),
                "category": categories.get(e.category_id),
                "subcategory": subs.get(e.subcategory_id),
                "amount": e.amount,
                "split": e.split_type,
                "created_at": e.created_at,
            }
        )

    return result


@router.get("/balance")
def get_balance(db: Session = Depends(get_db)):
    expenses = db.query(Expense).all()
    users = db.query(User).all()

    user_map = {u.id: u.name for u in users}

    balances = calculate_balances(expenses, users)

    readable = [
        {
            "user": user_map[user_id],
            "balance": round(amount, 2),
        }
        for user_id, amount in balances.items()
    ]

    all_zero = all(amount == 0 for amount in balances.values())

    return {
        "message": "All settled ✅" if all_zero else "See balances below",
        "balances": readable,
    }


@router.get("/settlements")
def get_settlements(db: Session = Depends(get_db)):
    expenses = db.query(Expense).all()
    users = db.query(User).all()

    balances = calculate_balances(expenses, users)
    settlements = simplify_settlements(balances)

    user_map = {u.id: u.name for u in users}

    readable = []
    for s in settlements:
        readable.append(
            {
                "from": user_map[s["from"]],
                "to": user_map[s["to"]],
                "amount": s["amount"],
            }
        )

    return readable


@router.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    expenses = db.query(Expense).all()
    users = db.query(User).all()

    user_map = {u.id: u.name for u in users}

    user_totals = {u.id: 0 for u in users}
    total_spent = 0

    for e in expenses:
        user_totals[e.paid_by] += e.amount
        total_spent += e.amount

    result = []
    for user_id, amount in user_totals.items():
        result.append(
            {
                "user": user_map[user_id],
                "total_spent": round(amount, 2),
            }
        )

    return {
        "total_spent": round(total_spent, 2),
        "per_user": result,
    }


@router.delete("/expenses/{id}")
def delete_expense(id: int, db: Session = Depends(get_db)):
    exp = db.get(Expense, id)

    if not exp:
        raise HTTPException(status_code=404, detail="Not found")

    sub = db.get(SubCategory, exp.subcategory_id)
    if sub and sub.usage_count > 0:
        sub.usage_count -= 1

    usage = (
        db.query(UserSubCategoryUsage)
        .filter_by(user_id=exp.paid_by, subcategory_id=exp.subcategory_id)
        .first()
    )
    if usage:
        usage.usage_count -= 1
        if usage.usage_count <= 0:
            db.delete(usage)

    db.delete(exp)
    db.commit()

    return {"message": "Deleted"}
