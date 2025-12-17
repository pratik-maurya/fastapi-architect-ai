from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware # <--- 1. Import this
from routes import router
from database import create_db_and_tables
from sqlmodel import Session, select
from database import engine, create_db_and_tables
from models import User            # <--- Import User
from security import get_password_hash # <--- Import Security

app = FastAPI()

# 2. Configure the Security Guard (CORS)
# This allows your Angular app to talk to this Python server
origins = [
    "http://localhost:4200",  # Allow Angular (Standard port)
    "http://localhost:3000",  # Allow React/Vue (Just in case)
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,    # Who is allowed to call us?
    allow_credentials=True,
    allow_methods=["*"],      # Allow all types: GET, POST, DELETE, etc.
    allow_headers=["*"],      # Allow all headers
)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()
    
    # NEW: Create a default admin user
    with Session(engine) as session:
        # Check if user already exists
        user = session.get(User, "admin")
        if not user:
            # Create the admin with a hashed password
            admin_user = User(
                username="admin",
                hashed_password=get_password_hash("admin123") # The password is 'admin123'
            )
            session.add(admin_user)
            session.commit()
            print("--- Default Admin User Created (User: admin / Pass: admin123) ---")

app.include_router(router)