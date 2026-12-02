from pydantic import BaseModel, Field


class Ingredient(BaseModel):
    name: str = Field(min_length=1)
    quantity: float = Field(gt=0)
    unit: str


class RecipeCreate(BaseModel):
    name: str = Field(min_length=1)
    category: str
    prep_time_min: int = Field(gt=0)
    ingredients: list[Ingredient] = []
    steps: list[str] = []
    tags: list[str] = []


class RecipeUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1)
    category: str | None = None
    prep_time_min: int | None = Field(default=None, gt=0)


class RatingCreate(BaseModel):
    rating: int = Field(ge=1, le=10)