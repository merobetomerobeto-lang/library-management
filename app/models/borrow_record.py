from datetime import datetime, timezone
from sqlalchemy import Column, Integer, ForeignKey, DateTime, Enum, String
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


class BorrowStatus(str, enum.Enum):
    borrowed = "borrowed"
    returned = "returned"


class BorrowRecord(Base):
    __tablename__ = "borrow_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    status = Column(Enum(BorrowStatus), default=BorrowStatus.borrowed, nullable=False)
    borrowed_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    returned_at = Column(DateTime(timezone=True), nullable=True)
    due_date = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", backref="borrow_records")
    book = relationship("Book", backref="borrow_records")
