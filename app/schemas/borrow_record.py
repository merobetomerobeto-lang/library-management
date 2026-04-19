from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from app.models.borrow_record import BorrowStatus


class BorrowRequest(BaseModel):
    book_id: int


class BorrowRecordResponse(BaseModel):
    id: int
    user_id: int
    book_id: int
    status: BorrowStatus
    borrowed_at: datetime
    returned_at: Optional[datetime]
    due_date: Optional[datetime]

    model_config = {"from_attributes": True}
