from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.book import Book
from app.schemas.book import BookCreate, BookUpdate, BookResponse
from app.core.cache import get_cached, set_cached, invalidate_cache, invalidate_pattern
from app.core.logger import logger

BOOKS_ALL_KEY = "books:all"


def _book_key(book_id: int) -> str:
    return f"books:{book_id}"


def get_all_books(db: Session) -> List[BookResponse]:
    cached = get_cached(BOOKS_ALL_KEY)
    if cached:
        return cached

    books = db.query(Book).filter(Book.is_active == True).all()
    data = [BookResponse.model_validate(b).model_dump(mode="json") for b in books]
    set_cached(BOOKS_ALL_KEY, data)
    return data


def get_book_by_id(db: Session, book_id: int) -> BookResponse:
    cached = get_cached(_book_key(book_id))
    if cached:
        return cached

    book = db.query(Book).filter(Book.id == book_id, Book.is_active == True).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    data = BookResponse.model_validate(book).model_dump(mode="json")
    set_cached(_book_key(book_id), data)
    return data


def create_book(db: Session, data: BookCreate) -> Book:
    existing = db.query(Book).filter(Book.isbn == data.isbn).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Book with this ISBN already exists")

    book = Book(**data.model_dump(), available_copies=data.total_copies)
    db.add(book)
    db.commit()
    db.refresh(book)
    invalidate_pattern("books:*")
    logger.info(f"Book created: id={book.id}, title={book.title}")
    return book


def update_book(db: Session, book_id: int, data: BookUpdate) -> Book:
    book = db.query(Book).filter(Book.id == book_id, Book.is_active == True).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    updates = data.model_dump(exclude_none=True)
    for field, value in updates.items():
        setattr(book, field, value)

    # Adjust available_copies if total_copies changed
    if "total_copies" in updates:
        borrowed = book.total_copies - book.available_copies
        book.available_copies = max(0, updates["total_copies"] - borrowed)

    db.commit()
    db.refresh(book)
    invalidate_cache(_book_key(book_id), BOOKS_ALL_KEY)
    logger.info(f"Book updated: id={book.id}")
    return book


def delete_book(db: Session, book_id: int) -> dict:
    book = db.query(Book).filter(Book.id == book_id, Book.is_active == True).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    book.is_active = False  # Soft delete
    db.commit()
    invalidate_cache(_book_key(book_id), BOOKS_ALL_KEY)
    logger.info(f"Book soft-deleted: id={book_id}")
    return {"message": f"Book {book_id} deleted successfully"}
