
from pydantic import BaseModel


class Recipe(BaseModel):
    Ingredients_required:list[str]
    Time:int
    recipe:list[str] 