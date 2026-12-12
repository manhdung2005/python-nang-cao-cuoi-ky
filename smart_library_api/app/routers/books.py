from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import require_librarian
from app.models.entities import User
from app.schemas.user_book import BookCreate, BookUpdate, BookOut
from app.services.user_book_service import BookService
from app.repositories.user_book_repo import BookRepository

router = APIRouter(prefix="/api/v1/books", tags=["Books"])

@router.get("/search", response_model=List[BookOut])
def search_books(
    title: Optional[str] = None,
    author: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return BookService.search_books(db, title, author)

@router.get("/", response_model=List[BookOut])
def get_all_books(db: Session = Depends(get_db)):
    return BookRepository.get_all(db)

@router.get("/{book_id}", response_model=BookOut)
def get_book_detail(book_id: int, db: Session = Depends(get_db)):
    book = BookRepository.get_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Không tìm thấy sách")
    return book

@router.post("/", response_model=BookOut, status_code=status.HTTP_201_CREATED)
def create_book(
    payload: BookCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_librarian)
):
    return BookService.create_book(db, payload)

@router.put("/{book_id}", response_model=BookOut)
def update_book(
    book_id: int,
    payload: BookUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_librarian)
):
    return BookService.update_book(db, book_id, payload)

@router.delete("/{book_id}")
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_librarian)
):
    return BookService.delete_book(db, book_id)