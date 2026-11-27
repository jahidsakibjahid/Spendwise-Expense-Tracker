from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from ..security import get_current_user

router = APIRouter(prefix="/transactions", tags=["Transactions"])

def owned_category(db: Session, user_id: int, category_id: int, kind: str):
    category = db.query(models.Category).filter_by(id=category_id, user_id=user_id, kind=kind).first()
    if not category:
        raise HTTPException(status_code=400, detail="Choose a category belonging to your account with the same transaction type")
    return category

@router.post("/", response_model=schemas.TransactionOut, status_code=201)
def create_transaction(data: schemas.TransactionCreate, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    owned_category(db, user.id, data.category_id, data.kind)
    item = models.Transaction(**data.model_dump(), user_id=user.id)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@router.get("/", response_model=list[schemas.TransactionOut])
def list_transactions(
    kind: str | None = Query(default=None, pattern="^(income|expense)$"),
    category_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    query = db.query(models.Transaction).filter(models.Transaction.user_id == user.id)
    if kind:
        query = query.filter(models.Transaction.kind == kind)
    if category_id:
        query = query.filter(models.Transaction.category_id == category_id)
    if start_date:
        query = query.filter(models.Transaction.transaction_date >= start_date)
    if end_date:
        query = query.filter(models.Transaction.transaction_date <= end_date)
    if search:
        query = query.filter(models.Transaction.title.ilike(f"%{search}%"))
    return query.order_by(models.Transaction.transaction_date.desc(), models.Transaction.id.desc()).all()

@router.patch("/{transaction_id}", response_model=schemas.TransactionOut)
def update_transaction(transaction_id: int, data: schemas.TransactionUpdate, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    item = db.query(models.Transaction).filter_by(id=transaction_id, user_id=user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Transaction not found")
    changes = data.model_dump(exclude_unset=True)
    new_kind = changes.get("kind", item.kind)
    new_category_id = changes.get("category_id", item.category_id)
    if "kind" in changes or "category_id" in changes:
        owned_category(db, user.id, new_category_id, new_kind)
    for key, value in changes.items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item

@router.delete("/{transaction_id}", status_code=204)
def delete_transaction(transaction_id: int, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    item = db.query(models.Transaction).filter_by(id=transaction_id, user_id=user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Transaction not found")
    db.delete(item)
    db.commit()
