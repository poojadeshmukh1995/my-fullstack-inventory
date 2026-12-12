from typing import Optional, List
from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import Session, select
from database import get_db
from models import Item, ItemBase


# This acts like an Angular Route Module with a structural path prefix configuration
router = APIRouter(
    prefix="/items",
    tags = ["items Management"]
)

@router.get("",response_model = List[Item])   # Hitting GET /items
def get_all_items(search:Optional[str] = None, limit: int = 5, offset:int = 0, db:Session = Depends(get_db)):

    statement = select(Item).where(Item.user_id == 1)
    
    if search:
        statement = statement.where(Item.name.contains(search))
    statement = statement.offset(offset).limit(limit)  
    return db.exec(statement).all()

@router.post("",response_model = Item)
def create_item(item_in:ItemBase, db:Session = Depends(get_db)):

    db_item = Item.model_validate(item_in)

    db_item.user_id = 1

    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

@router.put("/{item_id}", response_model=Item)  
def update_item(item_id: int, item_update: ItemBase, db: Session = Depends(get_db)):
    # 1. FIXED: Use an explicit select statement instead of db.get()
    statement = select(Item).where(Item.id == item_id)
    db_item = db.exec(statement).first()
    
    if not db_item:
        raise HTTPException(status_code=404, detail="Item Not found")
        
    # 2. Extract and update the data values safely
    update_data = item_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_item, key, value)
        
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

@router.delete("/{item_id}")  
def delete_item(item_id: int, db: Session = Depends(get_db)):
    # 3. FIXED: Use an explicit select statement instead of db.get()
    statement = select(Item).where(Item.id == item_id)
    item = db.exec(statement).first()
    
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
        
    db.delete(item)
    db.commit()
    return {"status": "Item deleted successfully", "deleted_id": item_id}
