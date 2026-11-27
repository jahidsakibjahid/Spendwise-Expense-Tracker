from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from ..database import get_db
from .. import models, schemas
from ..security import get_current_user

router = APIRouter(prefix="/summary", tags=["Monthly Summary"])

@router.get("/monthly", response_model=schemas.MonthlySummary)
def monthly_summary(
    year: int = Query(default_factory=lambda: date.today().year, ge=2000, le=2100),
    month: int = Query(default_factory=lambda: date.today().month, ge=1, le=12),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    rows = db.query(
        models.Transaction.kind,
        func.coalesce(func.sum(models.Transaction.amount), 0.0)
    ).filter(
        models.Transaction.user_id == user.id,
        extract("year", models.Transaction.transaction_date) == year,
        extract("month", models.Transaction.transaction_date) == month,
    ).group_by(models.Transaction.kind).all()
    totals = {kind: float(total) for kind, total in rows}
    income = totals.get("income", 0.0)
    expense = totals.get("expense", 0.0)
    return {"year": year, "month": month, "total_income": income, "total_expense": expense, "balance": income - expense}
