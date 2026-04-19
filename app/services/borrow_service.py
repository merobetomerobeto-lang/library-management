from datetime import datetime, timedelta, timezone
from typing import List
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.book import Book
from app.models.borrow_record import BorrowRecord, BorrowStatus
from app.models.user import User
from app.schemas.borrow_record import BorrowRecordResponse
from app.core.cache import get_cached, set_cached, invalidate_cache, invalidate_pattern
from app.core.config import settings
from app.core.logger import logger

BORROW_DAYS = 14  # Default loan period


def _history_key(user_id: int) -> str:
    return f"history:{user_id}"


def borrow_book(db: Session, user: User, book_id: int) -> BorrowRecord:
    # 1. Check borrow limit
    active_borrows = db.query(BorrowRecord).filter(
        BorrowRecord.user_id == user.id,
        BorrowRecord.status == BorrowStatus.borrowed,
    ).count()

    if active_borrows >= settings.MAX_BORROW_LIMIT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Borrow limit reached ({settings.MAX_BORROW_LIMIT} books max)",
        )

    # 2. Check book availability
    book = db.query(Book).filter(Book.id == book_id, Book.is_active == True).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    if book.available_copies < 1:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No copies available")

    # 3. Prevent duplicate active borrow
    already_borrowed = db.query(BorrowRecord).filter(
        BorrowRecord.user_id == user.id,
        BorrowRecord.book_id == book_id,
        BorrowRecord.status == BorrowStatus.borrowed,
    ).first()
    if already_borrowed:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You already have this book borrowed")

    # 4. Create record and decrement availability
    record = BorrowRecord(
        user_id=user.id,
        book_id=book_id,
        due_date=datetime.now(timezone.utc) + timedelta(days=BORROW_DAYS),
    )
    book.available_copies -= 1
    db.add(record)
    db.commit()
    db.refresh(record)

    invalidate_cache(f"books:{book_id}", "books:all", _history_key(user.id))
    logger.info(f"Book borrowed: user={user.id}, book={book_id}, record={record.id}")
    return record


def return_book(db: Session, user: User, record_id: int) -> BorrowRecord:
    record = db.query(BorrowRecord).filter(
        BorrowRecord.id == record_id,
        BorrowRecord.user_id == user.id,
        BorrowRecord.status == BorrowStatus.borrowed,
    ).first()

    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Active borrow record not found")

    record.status = BorrowStatus.returned
    record.returned_at = datetime.now(timezone.utc)
    record.book.available_copies += 1
    db.commit()
    db.refresh(record)

    invalidate_cache(f"books:{record.book_id}", "books:all", _history_key(user.id))
    logger.info(f"Book returned: user={user.id}, book={record.book_id}, record={record.id}")
    return record


def get_my_history(db: Session, user: User) -> List[BorrowRecordResponse]:
    cached = get_cached(_history_key(user.id))
    if cached:
        return cached

    records = db.query(BorrowRecord).filter(BorrowRecord.user_id == user.id).order_by(
        BorrowRecord.borrowed_at.desc()
    ).all()
    data = [BorrowRecordResponse.model_validate(r).model_dump(mode="json") for r in records]
    set_cached(_history_key(user.id), data)
    return data


def get_all_records(db: Session) -> List[BorrowRecordResponse]:
    """Admin only: view all borrow records."""
    cached = get_cached("history:all")
    if cached:
        return cached

    records = db.query(BorrowRecord).order_by(BorrowRecord.borrowed_at.desc()).all()
    data = [BorrowRecordResponse.model_validate(r).model_dump(mode="json") for r in records]
    set_cached("history:all", data)
    return data
