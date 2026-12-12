from typing import Optional, List
from sqlmodel import Field, SQLModel, Relationship
from sqlalchemy.orm import configure_mappers  # <-- 1. IMPORT THIS LOWER-LEVEL ENGINE HELPER

# ==========================================
# 1. USER SCHEMA & DATABASE TABLE
# ==========================================
class UserBase(SQLModel):
    username: str = Field(index=True, unique=True, min_length=3, max_length=50)

class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    password_hash: str  
    
    # Declare relationship string linking down to the Item table
    items: List["Item"] = Relationship(back_populates="owner")

# ==========================================
# 2. ITEM SCHEMA & DATABASE TABLE
# ==========================================
class ItemBase(SQLModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0.0)
    is_offer: Optional[bool] = False
    user_id: Optional[int] = Field(default=None, foreign_key="user.id")

class Item(ItemBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # Declare relationship string pointing back up to the User table
    owner: Optional[User] = Relationship(back_populates="items")

# ==========================================
# 3. FORCED RELATIONSHIP LINKING CORE
# ==========================================

# 2. FIXED: This forces SQLAlchemy to explicitly link User and Item mappers now!
configure_mappers()
