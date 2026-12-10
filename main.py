# # from fastapi import FastAPI
# # from typing import Optional 
# # from fastapi.middleware.cors import CORSMiddleware
# # from pydantic import BaseModel

# # app = FastAPI();

# # # 1. Define allowed origins (your Angular dev server)
# # origins = [
# #     "http://localhost:4200",
# #     "https://localhost:4200",
# # ]

# # # 2. Add the CORS middleware to the FastAPI app lifecycle
# # app.add_middleware(
# #     CORSMiddleware,
# #     allow_origins=origins,
# #     allow_credentials=True,
# #     allow_methods=["*"], # Allows GET, POST, PUT, DELETE, etc.
# #     allow_headers=["*"], # Allows all headers (e.g., Content-Type, Authorization)
# # )

# # class Item(BaseModel):
# #     name:str
# #     price: float
# #     is_offer: Optional[bool] = None 

# # @app.get("/")
# # def read_root():
# #     return {"message" : "Hello From Python Backend"}

# # @app.post("/items")
# # def create_item(item:Item):
# #     return {"status":"Item created successfully","data":Item}
    


# from typing import Optional, List  # Compatible with older Python versions
# from fastapi import FastAPI, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel

# app = FastAPI()

# origins = [
#     "http://localhost:4200",
#     "https://localhost:4200",
# ]

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=origins,
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# class Item(BaseModel):
#     id:Optional[int]=None
#     name: str
#     price: float
#     is_offer: Optional[bool] = None  # Replaced 'bool | None' for 100% compatibility

# Mock_DB: List[Item] = [
# Item(id=1,name='Gaming Laptop',price=1200,is_offer=True),
# Item(id=2,name='Mechanical Keybord',price=500,is_offer=False),
# ]    

# id_counter = 3

# @app.get("/")
# def read_root():
#     return {"message": "Hello from your Python Backend!"}

# @app.get("/items")
# def get_all_items():
#     return Mock_DB;

# @app.post("/items")
# def create_item(item: Item):
#     # Ensure we return a dictionary/JSON-serializable data structure
#     return {"status": "Item created successfully", "data": item.model_dump()}

# @app.post("/items")
# def add_item(item:Item):
#     global id_counter

#     item.id = id_counter
#     id_counter +=1

#     Mock_DB.append(item)
#     return {"status":"Item added successfully","data":Item}

# # @app.delete("/items/{item_id}")
# # def delete_item(item_id:int):
# #     return {"status":"Item deleted successfully","deleted_id": item_id}

# # DELETE: Remove an item by its ID from the array
# @app.delete("/items/{item_id}")
# def delete_item(item_id: int):
#     # Find the index of the item matching the target id
#     target_index = -1
#     for index, current_item in enumerate(MOCK_DB):
#         if current_item.id == item_id:
#             target_index = index
#             break
            
#     # If the item wasn't found in our list, return a clean 404 error
#     if target_index == -1:
#         raise HTTPException(status_code=404, detail=f"Item with ID {item_id} not found")
        
#     # Safely pop/remove the item out of the array using its index position
#     Mock_DB.pop(target_index)
    
#     return {"status": "Item deleted successfully", "deleted_id": item_id}


from typing import Optional, List
from fastapi import FastAPI, HTTPException, Depends  # <-- Ensure HTTPException is imported here!
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlmodel import Field, Session, SQLModel,create_engine, select
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse  
import os

# 1. Define the SQLite database file path
sqlite_file_name = "inventory.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url, connect_args={"check_same_thread":False})
IS_RENDER = os.environ.get("RENDER") is not None

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

# Configure CORS
origins = ["http://localhost:4200", "https://localhost:4200"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ItemBase(SQLModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0.0)
    is_offer: Optional[bool] = False

# Pydantic schema
class Item(ItemBase,table = True) :
    id: Optional[int] = Field(default=None,primary_key=True)
    # name: str = Field(min_length=1, max_length=100)
    # price: float = Field(gt=0.0)
    # is_offer: Optional[bool] = False

    class Config:
        # Enforces type and constraint validations at runtime
        from_attributes = True

# # In-memory mock list database
# MOCK_DB: List[Item] = [
#     Item(id=1, name="Gaming Laptop", price=1200.50, is_offer=True),
#     Item(id=2, name="Mechanical Keyboard", price=89.99, is_offer=False)
# ]

# # Track the ID auto-increment counter
# id_counter = 3



if IS_RENDER:
    # On Render, save the database inside the open, readable '/tmp' directory
    sqlite_file_name = "/tmp/inventory.db"
else:
    # Locally on your machine, keep it standard
    sqlite_file_name = "inventory.db"

sqlite_url = f"sqlite:///{sqlite_file_name}"
engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})

@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)

def get_db():
    with Session(engine) as session:
        yield session
        

# @app.get("/items")
# def get_all_items():
#     return MOCK_DB

@app.get("/items", response_model=List[Item])
def get_all_items(search: Optional[str] = None, 
                  limit:int=5,
                  offset:int = 0,
                  db: Session = Depends(get_db)):
    # 1. Start with the baseline query (SELECT * FROM item)
    statement = select(Item)
    
    # 2. If Angular appended '?search=something', add the WHERE condition
    if search:
        statement = statement.where(Item.name.contains(search))

    statement = statement.offset(offset).limit(limit)
        
    # 3. Execute whatever the final statement is and return it
    results = db.exec(statement).all()
    return results



# @app.post("/items")
# def create_item(item: Item):
#     global id_counter
#     item.id = id_counter
#     id_counter += 1
#     MOCK_DB.append(item)
#     return {"status": "Item created successfully", "data": item}

@app.post("/items", response_model=Item)
def create_Item(item_in: ItemBase, db: Session = Depends(get_db)): # 1. Accept ItemBase schema
    # 2. Transform the validated incoming request schema data into a true DB row table record
    db_item = Item.model_validate(item_in) 
    
    # 3. Add to your SQLite tables session stream
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

# @app.post("/items",response_model=Item)
# def create_Item(item: Item, db: Session = Depends(get_db)):
#     db.add(item)
#     db.commit()
#     db.refresh(item)
#     return item

# FIXED: Completely bulletproof delete function using global tracking and proper exceptions
# @app.delete("/items/{item_id}")
# def delete_item(item_id: int):
#     global MOCK_DB
    
#     # Check if the item exists in our current list array
#     item_exists = any(x.id == item_id for x in MOCK_DB)
    
#     if not item_exists:
#         raise HTTPException(status_code=404, detail="Item not found")
        
#     # Rebuild the list filtering out the deleted item ID safely
#     MOCK_DB = [x for x in MOCK_DB if x.id != item_id]
    
#     return {"status": "Item deleted successfully", "deleted_id": item_id}

@app.delete("/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    # Fetch the item row by its primary key id
    item = db.get(Item, item_id)
    
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
        
    db.delete(item)      # Stage the deletion
    db.commit()          # Write changes to the .db file
    return {"status": "Item deleted successfully", "deleted_id": item_id}

@app.delete("/items")
def delete_all_items(db:Session = Depends(get_db)):
    statement = select(Item)
    results = db.exec(statement).all()

    for item in results:
     db.delete(item)

     db.commit()
     return {"status":"Success","message":f"successfuly deleted{len(results)} items."}


@app.put("/items/{item_id}",response_model=Item)
def update_item(item_id:int, item_update:ItemBase,db:Session= Depends(get_db)):
    db_item = db.get(Item, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail = "Item Not found")

    update_data = item_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_item, key, value)
        
    # 3. Commit changes to the SQLite file
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@app.get("/{filename}")
def get_root_static_file(filename: str):
    static_file_path = os.path.join("static", filename)
    if os.path.exists(static_file_path):
        return FileResponse(static_file_path)
    # If the specific file doesn't exist, hand off control down the pipeline
    raise HTTPException(status_code=404)

# 3. Mount the main directory so child paths load cleanly
app.mount("/static", StaticFiles(directory="static"), name="static")

# 4. Fallback Catch-all: ONLY serves the index layout for deep frontend page routes
@app.get("/{catchall:path}")
def serve_frontend(catchall: str):
    return FileResponse("static/index.html")

