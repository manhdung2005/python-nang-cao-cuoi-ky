from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, require_librarian
from app.models.entities import User
from app.schemas.borrow import BorrowRequest, ApproveRequest, ReturnRequest, BorrowOut, OverdueOut
from app.services.borrow_service import BorrowService

router = APIRouter(prefix="/api/v1/borrows", tags=["Borrows & Fines"])

@router.post("/", response_model=BorrowOut, status_code=status.HTTP_201_CREATED)
def register_borrow(
    payload: BorrowRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return BorrowService.request_borrow(db, current_user, payload.book_id)

@router.post("/{borrow_id}/approve", response_model=BorrowOut)
def approve_borrow(
    borrow_id: int,
    payload: ApproveRequest = ApproveRequest(),
    db: Session = Depends(get_db),
    _: User = Depends(require_librarian)
):
    return BorrowService.approve_borrow(db, borrow_id, payload.borrow_days)

@router.post("/{borrow_id}/return", response_model=BorrowOut)
def confirm_return(
    borrow_id: int,
    payload: ReturnRequest = ReturnRequest(),
    db: Session = Depends(get_db),
    _: User = Depends(require_librarian)
):
    return BorrowService.return_book(db, borrow_id, payload.return_date)

@router.get("/my-history", response_model=List[BorrowOut])
def my_borrow_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return BorrowService.get_my_history(db, current_user.id)

@router.get("/overdue", response_model=List[OverdueOut])
def list_overdue_readers(
    db: Session = Depends(get_db),
    _: User = Depends(require_librarian)
):
    return BorrowService.get_overdue_list(db)