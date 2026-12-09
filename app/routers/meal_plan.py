import random

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.food import Food
from app.models.meal_plan import MealPlan
from app.models.user import User
from app.schemas.meal_plan import (
    GeneratedMeal,
    MealPlanCreate,
    MealPlanGenerateRequest,
    MealPlanGenerateResponse,
    MealPlanResponse,
)

router = APIRouter(
    prefix="/meal-plans",
    tags=["Meal Plans"],
)


@router.post("/", response_model=MealPlanResponse, status_code=201)
def create_meal_plan(
    meal_plan: MealPlanCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    food = db.query(Food).filter(Food.id == meal_plan.food_id).first()

    if food is None:
        raise HTTPException(status_code=404, detail="Food not found")

    new_meal_plan = MealPlan(
        user_id=current_user.id,
        food_id=meal_plan.food_id,
        meal_type=meal_plan.meal_type,
        scheduled_date=meal_plan.scheduled_date,
        servings=meal_plan.servings,
    )

    db.add(new_meal_plan)
    db.commit()
    db.refresh(new_meal_plan)

    return new_meal_plan


@router.get("/", response_model=list[MealPlanResponse])
def get_meal_plans(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(MealPlan).filter(MealPlan.user_id == current_user.id).all()


@router.post("/generate", response_model=MealPlanGenerateResponse, status_code=200)
def generate_meal_plan(
    request: MealPlanGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    meals = []
    meal_types = ["breakfast", "lunch", "dinner"]

    for meal_type in meal_types:
        foods = db.query(Food).all()

        excluded = {name.lower() for name in request.excluded_foods}
        foods = [food for food in foods if food.name and food.name.lower() not in excluded]

        if request.preferences:
            preferred_categories = {pref.lower() for pref in request.preferences}
            preferred_foods = [
                food
                for food in foods
                if food.category and food.category.lower() in preferred_categories
            ]
            if preferred_foods:
                foods = preferred_foods

        if not foods:
            continue

        selected_food = random.choice(foods)
        meals.append(
            GeneratedMeal(
                meal_type=meal_type,
                food_id=selected_food.id,
                food_name=selected_food.name,
                calories=selected_food.calories,
            )
        )

        db.add(
            MealPlan(
                user_id=current_user.id,
                food_id=selected_food.id,
                meal_type=meal_type,
                scheduled_date=request.scheduled_date,
                servings=1,
            )
        )

    if not meals:
        raise HTTPException(status_code=404, detail="No suitable foods found")

    db.commit()

    return MealPlanGenerateResponse(
        scheduled_date=request.scheduled_date,
        meals=meals,
    )