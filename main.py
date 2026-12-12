from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlmodel import SQLModel
from database import engine

# 1. FIXED: Models MUST be imported first before routers to register table metadata!
from models import Item, User  

# 2. Now import your feature routers
from routers import items
import os

app = FastAPI()

# Global CORS configurations
origins = ["http://localhost:4200", "https://localhost:4200"]
app.add_middleware(
    CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"]
)

# 3. This will now find both 'user' and 'item' tables in metadata and build them perfectly!
@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)
    
    # Inline seed helper to guarantee your default User exists
    from sqlmodel import Session, select
    with Session(engine) as session:
        existing_admin = session.exec(select(User).where(User.username == "admin_manager")).first()
        if not existing_admin:
            mock_admin = User(username="admin_manager", password_hash="fake_hash_string")
            session.add(mock_admin)
            session.commit()
            print("🚀 Relational Database Seeded Successfully!")

# Injects all item endpoints
app.include_router(items.router)

# Production monolith static file asset rules
@app.get("/{filename}")
def get_root_static_file(filename: str):
    static_file_path = os.path.join("static", filename)
    if os.path.exists(static_file_path):
        return FileResponse(static_file_path)
    return FileResponse("static/index.html")

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/{catchall:path}")
def serve_frontend(catchall: str):
    return FileResponse("static/index.html")
