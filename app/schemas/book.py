from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class BookCreate(BaseModel):
    title: str = Field(..., min_length=1)
    author: str = Field(..., min_length=1)
    isbn: str = Field(..., min_length=10, max_length=13)
    description: Optional[str] = None
    total_copies: int = Field(default=1, ge=1)


class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    description: Optional[str] = None
    total_copies: Optional[int] = Field(default=None, ge=1)


class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    isbn: str
    description: Optional[str]
    total_copies: int
    available_copies: int
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
