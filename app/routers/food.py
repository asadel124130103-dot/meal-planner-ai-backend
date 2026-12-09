import random

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.food import Food
from app.schemas.food import FoodCreate, FoodResponse

router = APIRouter(
    prefix="/foods",
    tags=["Foods"],
)


@router.get("/recommend/")
def recommend_food(
    category: str = None,
    limit: int = 5,
    db: Session = Depends(get_db),
):
    if limit < 1 or limit > 50:
        raise HTTPException(
            status_code=400,
            detail="Limit harus antara 1 sampai 50",
        )

    query = db.query(Food)

    if category:
        query = query.filter(Food.category.ilike(f"%{category}%"))

    foods = query.all()

    if not foods:
        raise HTTPException(
            status_code=404,
            detail="Tidak ada makanan ditemukan",
        )

    random.shuffle(foods)

    return foods[:limit]


@router.post("/", response_model=FoodResponse)
def create_food(food: FoodCreate, db: Session = Depends(get_db)):
    new_food = Food(**food.model_dump())

    db.add(new_food)
    db.commit()
    db.refresh(new_food)

    return new_food


@router.get("/", response_model=list[FoodResponse])
def get_foods(db: Session = Depends(get_db)):
    return db.query(Food).all()


@router.get("/search/")
def search_food(name: str, db: Session = Depends(get_db)):
    foods = db.query(Food).filter(Food.name.ilike(f"%{name}%")).all()
    return foods


@router.post("/bulk/")
def create_food_bulk(foods: list[FoodCreate], db: Session = Depends(get_db)):
    new_foods = [Food(**food.model_dump()) for food in foods]

    db.add_all(new_foods)
    db.commit()

    return {
        "message": "Foods successfully added",
        "total": len(new_foods),
    }


@router.get("/{food_id}", response_model=FoodResponse)
def get_food(food_id: int, db: Session = Depends(get_db)):
    food = db.query(Food).filter(Food.id == food_id).first()

    if food is None:
        raise HTTPException(status_code=404, detail="Food not found")

    return food

@router.get("/search/")
def search_food(
    keyword: str,
    db: Session = Depends(get_db)
):
    foods = db.query(Food).filter(
        Food.name.ilike(f"%{keyword}%") |
        Food.category.ilike(f"%{keyword}%")
    ).all()

    if not foods:
        raise HTTPException(
            status_code=404,
            detail="Makanan tidak ditemukan"
        )

    return foods

@router.put("/{food_id}", response_model=FoodResponse)
def update_food(
    food_id: int,
    updated_food: FoodCreate,
    db: Session = Depends(get_db),
):
    food = db.query(Food).filter(Food.id == food_id).first()

    if food is None:
        raise HTTPException(status_code=404, detail="Food not found")

    for key, value in updated_food.model_dump().items():
        setattr(food, key, value)

    db.commit()
    db.refresh(food)

    return food


@router.delete("/{food_id}")
def delete_food(food_id: int, db: Session = Depends(get_db)):
    food = db.query(Food).filter(Food.id == food_id).first()

    if food is None:
        raise HTTPException(status_code=404, detail="Food not found")

    db.delete(food)
    db.commit()

    return {"message": "Food successfully deleted"}


@router.delete("/cleanup/")
def cleanup_foods(db: Session = Depends(get_db)):
    foods = db.query(Food).all()
    deleted = 0

    for food in foods:
        if food.name.strip().lower() == "string":
            db.delete(food)
            deleted += 1

    db.commit()

    return {
        "message": "Cleanup successful",
        "deleted": deleted,
    }

