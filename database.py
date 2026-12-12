from sqlmodel import Session, SQLModel, create_engine
import os

IS_RENDER = os.environ.get("RENDER") is not None
sqlite_file_name = "/tmp/inventory.db" if IS_RENDER else "inventory.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url,connect_args={"check_same_thread":False})

def get_db():
    with Session(engine) as session:
        yield session