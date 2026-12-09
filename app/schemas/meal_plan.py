from datetime import date
from typing import List

from pydantic import BaseModel, ConfigDict, Field


class MealPlanCreate(BaseModel):
    food_id: int
    meal_type: str
    scheduled_date: date
    servings: int = 1


class MealPlanResponse(BaseModel):
    id: int
    user_id: int
    food_id: int
    meal_type: str
    scheduled_date: date
    servings: int

    model_config = ConfigDict(from_attributes=True)


class MealPlanGenerateRequest(BaseModel):
    scheduled_date: date
    preferences: List[str] = Field(default_factory=list)
    excluded_foods: List[str] = Field(default_factory=list)


class GeneratedMeal(BaseModel):
    meal_type: str
    food_id: int
    food_name: str
    calories: float


class MealPlanGenerateResponse(BaseModel):
    scheduled_date: date
    meals: List[GeneratedMeal]