from sqlalchemy import Column, Integer, String, Date, ForeignKey
from app.core.database import Base


class MealPlan(Base):
    __tablename__ = "meal_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    food_id = Column(Integer, ForeignKey("foods.id"), nullable=False)
    meal_type = Column(String(50), nullable=False)
    scheduled_date = Column(Date, nullable=False)
    servings = Column(Integer, default=1)