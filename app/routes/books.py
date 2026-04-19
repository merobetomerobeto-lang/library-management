from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models.user import User
from app.schemas.book import BookCreate, BookUpdate, BookResponse
from app.services import book_service

router = APIRouter(prefix="/api/books", tags=["Books"])


@router.get("/", response_model=List[BookResponse])
def list_books(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    """Get all active books. Cached."""
    return book_service.get_all_books(db)


@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    """Get a single book by ID. Cached."""
    return book_service.get_book_by_id(db, book_id)


@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(
    data: BookCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Create a new book. Admin only."""
    return book_service.create_book(db, data)


@router.put("/{book_id}", response_model=BookResponse)
def update_book(
    book_id: int,
    data: BookUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Update a book. Admin only."""
    return book_service.update_book(db, book_id, data)


@router.delete("/{book_id}", status_code=status.HTTP_200_OK)
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Soft-delete a book. Admin only."""
    return book_service.delete_book(db, book_id)
