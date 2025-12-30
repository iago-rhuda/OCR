# src/domain/receipt.py
from typing import List, Optional
from decimal import Decimal
from pydantic import BaseModel
from sqlmodel import SQLModel, Field, Relationship

# ==========================================
# 1. SCHEMAS (API/AI Contract)
# ==========================================

class ReceiptTaxSchema(BaseModel):
    tax_name: str       # Ex: "VAT 20%" or "Sales Tax"
    tax_amount: Decimal # Monetary value of tax

class ReceiptItemSchema(BaseModel):
    description: str
    quantity: float
    unit_price: Decimal # <--- NEW: Unit price
    total_price: Decimal

class ReceiptSchema(BaseModel):
    merchant_name: Optional[str] = None
    date: Optional[str] = None
    total_amount: Optional[Decimal] = None
    payment_method: Optional[str] = None # <--- NEW: "Credit Card", "Cash"
    
    # Nested lists
    items: List[ReceiptItemSchema] = []
    taxes: List[ReceiptTaxSchema] = []   # <--- NEW: List of taxes

# ==========================================
# 2. TABLES (PostgreSQL Database)
# ==========================================

# Taxes Table (Child)
class ReceiptTax(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    tax_name: str
    tax_amount: Decimal
    
    # Link with Parent
    receipt_id: Optional[int] = Field(default=None, foreign_key="receipt.id")
    receipt: Optional["Receipt"] = Relationship(back_populates="taxes")

# Items Table (Child)
class ReceiptItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    description: str
    quantity: float
    unit_price: Decimal # <--- NEW
    total_price: Decimal
    
    # Link with Parent
    receipt_id: Optional[int] = Field(default=None, foreign_key="receipt.id")
    receipt: Optional["Receipt"] = Relationship(back_populates="items")

# Receipt Table (Parent)
class Receipt(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    merchant_name: Optional[str] = Field(default=None)
    date: Optional[str] = Field(default=None)
    total_amount: Optional[Decimal] = Field(default=None)
    payment_method: Optional[str] = Field(default=None) # <--- NEW
    
    # Relationships (Parent "owns" these lists)
    # lazy="selectin" loads everything at once to avoid API hangs
    items: List["ReceiptItem"] = Relationship(
        back_populates="receipt",
        sa_relationship_kwargs={"lazy": "selectin", "cascade": "all, delete"}
    )
    
    taxes: List["ReceiptTax"] = Relationship(
        back_populates="receipt",
        sa_relationship_kwargs={"lazy": "selectin", "cascade": "all, delete"}
    )
