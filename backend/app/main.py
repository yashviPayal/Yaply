from fastapi import FastAPI

from .db.database import engine, Base

from .models.user import User
from .models.challenge import Challenge
from .models.attempt import Attempt

from .api import users
from .api import challenges
from .api import attempts


app = FastAPI(
    title="Articulate AI API"
)


# Create database tables
Base.metadata.create_all(bind=engine)


# Register API routes
app.include_router(users.router)
app.include_router(challenges.router)
app.include_router(attempts.router)


@app.get("/")
def root():
    return {
        "message": "Articulate AI backend is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.get("/db-test")
def db_test():
    return {
        "status": "database connected"
    }