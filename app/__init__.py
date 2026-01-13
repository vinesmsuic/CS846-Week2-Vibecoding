from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import router
from app.models import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import logging
from app.database import SessionLocal
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_app():
    # Initialize FastAPI app
    app = FastAPI()

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routes
    app.include_router(router)

    # Create database tables
    Base.metadata.create_all(bind=engine)

    # Configure logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger("microblogging_app")
    file_handler = logging.FileHandler("app.log")
    file_handler.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return app

app = create_app()

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
def serve_home():
    with open("templates/index.html") as f:
        return f.read()

@app.get("/test-direct")
def test_direct():
    return {"message": "Direct test route is working!"}

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db = SessionLocal