from fastapi import FastAPI
from .database import engine, Base
from .models import User

app = FastAPI(title="Articulate AI API")


Base.metadata.create_all(bind=engine)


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