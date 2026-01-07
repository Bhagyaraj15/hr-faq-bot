from fastapi import FastAPI
from dotenv import load_dotenv

load_dotenv()
from fastapi.middleware.cors import CORSMiddleware
from app.routers import chat, admin
from app.database import engine, Base, SessionLocal
from app.services.search import search_engine

# Create Tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all for MVP/local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup
@app.on_event("startup")
def startup_event():
    # Initialize Search Engine
    db = SessionLocal()
    try:
        count = search_engine.rebuild_index(db)
        print(f"Search index built with {count} documents.")
    finally:
        db.close()

app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])
