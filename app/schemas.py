from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from typing import Literal

class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class UserOut(BaseModel):
    id: int
    name: str
    email: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    kind: Literal["income", "expense"]

class CategoryOut(BaseModel):
    id: int
    name: str
    kind: str
    model_config = ConfigDict(from_attributes=True)

class TransactionCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    amount: float = Field(gt=0)
    kind: Literal["income", "expense"]
    category_id: int
    transaction_date: date
    note: str | None = Field(default=None, max_length=500)

class TransactionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=150)
    amount: float | None = Field(default=None, gt=0)
    kind: Literal["income", "expense"] | None = None
    category_id: int | None = None
    transaction_date: date | None = None
    note: str | None = Field(default=None, max_length=500)

class TransactionOut(BaseModel):
    id: int
    title: str
    amount: float
    kind: str
    note: str | None
    transaction_date: date
    category_id: int
    model_config = ConfigDict(from_attributes=True)

class MonthlySummary(BaseModel):
    year: int
    month: int
    total_income: float
    total_expense: float
    balance: float
