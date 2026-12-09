
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

from app.core.database import Base, engine
from app.models import User, Food, MealPlan
from app.routers import food, meal_plan, auth


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Meal Planner AI API",
    description="Backend API with SQLite Database",
    version="1.0.0",
    lifespan=lifespan,
)
app = FastAPI(
    swagger_ui_parameters={
        "persistAuthorization": True
    }
)

app.include_router(food.router)
app.include_router(meal_plan.router)
app.include_router(auth.router)

@app.get("/")
def home():
    return {
        "message": "Meal Planner AI Backend is running!"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/db-check")
def database_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "database": "connected",
            "status": "success"
        }

    except Exception as e:
        return {
            "database": "disconnected",
            "error": str(e)
        }