from datetime import date
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.entities import BorrowRecord

class BorrowRepository:
    @staticmethod
    def get_by_id(db: Session, borrow_id: int) -> Optional[BorrowRecord]:
        return db.query(BorrowRecord).filter(BorrowRecord.id == borrow_id).first()

    @staticmethod
    def count_active_by_user(db: Session, user_id: int) -> int:
        # Đếm tất cả phiếu chưa trả (bao gồm đang chờ duyệt và đang mượn)
        return db.query(BorrowRecord).filter(
            BorrowRecord.user_id == user_id,
            BorrowRecord.return_date.is_(None)
        ).count()

    @staticmethod
    def get_active_by_user_and_book(db: Session, user_id: int, book_id: int) -> Optional[BorrowRecord]:
        return db.query(BorrowRecord).filter(
            BorrowRecord.user_id == user_id,
            BorrowRecord.book_id == book_id,
            BorrowRecord.return_date.is_(None)
        ).first()

    @staticmethod
    def get_history_by_user(db: Session, user_id: int) -> List[BorrowRecord]:
        return db.query(BorrowRecord).filter(BorrowRecord.user_id == user_id).order_by(BorrowRecord.id.desc()).all()

    @staticmethod
    def get_overdue_records(db: Session, today: date) -> List[BorrowRecord]:
        return db.query(BorrowRecord).filter(
            BorrowRecord.borrow_date.is_not(None),
            BorrowRecord.return_date.is_(None),
            BorrowRecord.due_date < today
        ).all()