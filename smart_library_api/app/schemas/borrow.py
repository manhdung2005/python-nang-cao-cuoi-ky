from datetime import date
from typing import Optional
from pydantic import BaseModel, Field

class BorrowRequest(BaseModel):
    book_id: int = Field(..., gt=0)

class ApproveRequest(BaseModel):
    borrow_days: int = Field(default=14, ge=1, le=60)

class ReturnRequest(BaseModel):
    return_date: Optional[date] = None  # Nếu không truyền sẽ lấy ngày hôm nay

class BorrowOut(BaseModel):
    id: int
    user_id: int
    book_id: int
    borrow_date: Optional[date]
    due_date: Optional[date]
    return_date: Optional[date]
    fine_amount: int
    status_label: str

class OverdueOut(BaseModel):
    borrow_id: int
    student_code: str
    full_name: str
    book_title: str
    borrow_date: date
    due_date: date
    overdue_days: int
    estimated_fine: int