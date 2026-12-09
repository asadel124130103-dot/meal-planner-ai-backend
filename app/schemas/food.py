from pydantic import BaseModel, ConfigDict
from typing import Optional


class FoodCreate(BaseModel):
    name: str
    calories: float
    protein: float = 0
    carbohydrates: float = 0
    fat: float = 0
    category: Optional[str] = None


class FoodResponse(FoodCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)