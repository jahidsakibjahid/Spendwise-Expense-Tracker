from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from ..security import get_current_user

router = APIRouter(prefix="/categories", tags=["Categories"])

@router.get("/", response_model=list[schemas.CategoryOut])
def list_categories(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    return db.query(models.Category).filter(models.Category.user_id == user.id).order_by(models.Category.kind, models.Category.name).all()

@router.post("/", response_model=schemas.CategoryOut, status_code=201)
def create_category(data: schemas.CategoryCreate, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    exists = db.query(models.Category).filter_by(user_id=user.id, name=data.name, kind=data.kind).first()
    if exists:
        raise HTTPException(status_code=409, detail="Category already exists")
    category = models.Category(name=data.name, kind=data.kind, user_id=user.id)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category

@router.delete("/{category_id}", status_code=204)
def delete_category(category_id: int, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    category = db.query(models.Category).filter_by(id=category_id, user_id=user.id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    if db.query(models.Transaction).filter_by(category_id=category.id, user_id=user.id).first():
        raise HTTPException(status_code=409, detail="Category is in use; delete its transactions first")
    db.delete(category)
    db.commit()
