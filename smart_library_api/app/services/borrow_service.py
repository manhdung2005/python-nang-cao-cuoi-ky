from datetime import date, timedelta
from typing import List, Optional
from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session
from app.models.entities import User, Book, BorrowRecord
from app.repositories.borrow_repo import BorrowRepository
from app.core.config import MAX_BORROW_BOOKS, DEFAULT_BORROW_DAYS, FINE_PER_DAY

class BorrowService:
    @staticmethod
    def _format_borrow(record: BorrowRecord) -> dict:
        if record.borrow_date is None:
            status_label = "PENDING_APPROVAL"
        elif record.return_date is None:
            status_label = "BORROWED"
        else:
            status_label = "RETURNED"

        return {
            "id": record.id,
            "user_id": record.user_id,
            "book_id": record.book_id,
            "borrow_date": record.borrow_date,
            "due_date": record.due_date,
            "return_date": record.return_date,
            "fine_amount": record.fine_amount,
            "status_label": status_label,
        }

    @staticmethod
    def request_borrow(db: Session, user: User, book_id: int) -> dict:
        if user.role != "READER":
            raise HTTPException(status_code=403, detail="Chỉ tài khoản READER mới được đăng ký mượn sách")

        book = db.query(Book).filter(Book.id == book_id).first()
        if not book:
            raise HTTPException(status_code=404, detail="Không tìm thấy sách")
        if book.available_copies <= 0:
            raise HTTPException(status_code=400, detail="Sách đã hết (available_copies == 0)")

        if BorrowRepository.get_active_by_user_and_book(db, user.id, book_id):
            raise HTTPException(status_code=400, detail="Bạn đang có phiếu mượn/chờ duyệt cho cuốn sách này")

        active_count = BorrowRepository.count_active_by_user(db, user.id)
        if active_count >= MAX_BORROW_BOOKS:
            raise HTTPException(
                status_code=400,
                detail=f"Độc giả chỉ được mượn tối đa {MAX_BORROW_BOOKS} cuốn sách cùng lúc"
            )

        record = BorrowRecord(
            user_id=user.id,
            book_id=book_id,
            borrow_date=None,
            due_date=None,
            return_date=None,
            fine_amount=0
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return BorrowService._format_borrow(record)

    @staticmethod
    def approve_borrow(db: Session, borrow_id: int, borrow_days: int = DEFAULT_BORROW_DAYS) -> dict:
        record = BorrowRepository.get_by_id(db, borrow_id)
        if not record:
            raise HTTPException(status_code=404, detail="Không tìm thấy phiếu mượn")
        if record.borrow_date is not None or record.return_date is not None:
            raise HTTPException(status_code=400, detail="Phiếu mượn không ở trạng thái chờ duyệt")

        # Cập nhật nguyên tử (Atomic Update) chống Race Condition khi 2 người duyệt cuốn cuối cùng
        stmt = (
            update(Book)
            .where(Book.id == record.book_id, Book.available_copies > 0)
            .values(available_copies=Book.available_copies - 1)
        )
        result = db.execute(stmt)
        if result.rowcount == 0:
            db.rollback()
            raise HTTPException(status_code=400, detail="Sách đã hết bản khả dụng để duyệt mượn")

        today = date.today()
        record.borrow_date = today
        record.due_date = today + timedelta(days=borrow_days)
        db.commit()
        db.refresh(record)
        return BorrowService._format_borrow(record)

    @staticmethod
    def return_book(db: Session, borrow_id: int, return_date_input: Optional[date] = None) -> dict:
        record = BorrowRepository.get_by_id(db, borrow_id)
        if not record:
            raise HTTPException(status_code=404, detail="Không tìm thấy phiếu mượn")
        if record.borrow_date is None:
            raise HTTPException(status_code=400, detail="Phiếu này chưa được duyệt mượn nên không thể trả")
        if record.return_date is not None:
            raise HTTPException(status_code=400, detail="Phiếu mượn này đã được xác nhận trả trước đó")

        actual_return = return_date_input or date.today()
        if actual_return < record.borrow_date:
            raise HTTPException(status_code=400, detail="Ngày trả không được nhỏ hơn ngày mượn")

        overdue_days = max(0, (actual_return - record.due_date).days)
        fine = overdue_days * FINE_PER_DAY

        record.return_date = actual_return
        record.fine_amount = fine

        book = db.query(Book).filter(Book.id == record.book_id).first()
        if book and book.available_copies < book.total_copies:
            book.available_copies += 1

        db.commit()
        db.refresh(record)
        return BorrowService._format_borrow(record)

    @staticmethod
    def get_my_history(db: Session, user_id: int) -> List[dict]:
        records = BorrowRepository.get_history_by_user(db, user_id)
        return [BorrowService._format_borrow(r) for r in records]

    @staticmethod
    def get_overdue_list(db: Session) -> List[dict]:
        today = date.today()
        records = BorrowRepository.get_overdue_records(db, today)
        output = []
        for r in records:
            days = (today - r.due_date).days
            output.append({
                "borrow_id": r.id,
                "student_code": r.user.student_code,
                "full_name": r.user.full_name,
                "book_title": r.book.title,
                "borrow_date": r.borrow_date,
                "due_date": r.due_date,
                "overdue_days": days,
                "estimated_fine": days * FINE_PER_DAY,
            })
        return output