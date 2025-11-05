# Optional: run to create (or reset) the SQLite DB
import os
if os.path.exists("app.db"):
    print("Removing existing app.db")
    os.remove("app.db")
from app import Base, engine
Base.metadata.create_all(bind=engine)
print("Database initialized.")
