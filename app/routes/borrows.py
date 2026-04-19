from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models.user import User
from app.schemas.borrow_record import BorrowRequest, BorrowRecordResponse
from app.services import borrow_service

router = APIRouter(prefix="/api/borrows", tags=["Borrow Records"])


@router.post("/borrow", response_model=BorrowRecordResponse, status_code=201)
def borrow_book(
    data: BorrowRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Borrow a book. Members & admins."""
    return borrow_service.borrow_book(db, current_user, data.book_id)


@router.post("/return/{record_id}", response_model=BorrowRecordResponse)
def return_book(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return a borrowed book."""
    return borrow_service.return_book(db, current_user, record_id)


@router.get("/my-history", response_model=List[BorrowRecordResponse])
def my_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get current user's borrow history. Cached."""
    return borrow_service.get_my_history(db, current_user)


@router.get("/all", response_model=List[BorrowRecordResponse])
def all_records(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Get all borrow records across all users. Admin only. Cached."""
    return borrow_service.get_all_records(db)
