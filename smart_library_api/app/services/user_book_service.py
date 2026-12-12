from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.entities import User, Book
from app.schemas.user_book import UserRegister, UserLogin, BookCreate, BookUpdate
from app.repositories.user_book_repo import UserRepository, BookRepository
from app.core.security import hash_password, verify_password, create_access_token

class AuthService:
    @staticmethod
    def register(db: Session, payload: UserRegister) -> User:
        if UserRepository.get_by_student_code(db, payload.student_code):
            raise HTTPException(status_code=400, detail="Mã sinh viên đã được đăng ký")
        new_user = User(
            student_code=payload.student_code,
            full_name=payload.full_name,
            hashed_password=hash_password(payload.password),
            role="READER"
        )
        return UserRepository.create(db, new_user)

    @staticmethod
    def login(db: Session, payload: UserLogin) -> dict:
        user = UserRepository.get_by_student_code(db, payload.student_code)
        if not user or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Sai mã sinh viên hoặc mật khẩu"
            )
        token = create_access_token({"sub": user.student_code, "role": user.role})
        return {"access_token": token, "token_type": "bearer"}


class BookService:
    @staticmethod
    def create_book(db: Session, payload: BookCreate) -> Book:
        if BookRepository.get_by_isbn(db, payload.isbn):
            raise HTTPException(status_code=400, detail="Mã ISBN đã tồn tại")
        avail = payload.total_copies if payload.available_copies is None else payload.available_copies
        if avail > payload.total_copies:
            raise HTTPException(status_code=400, detail="available_copies không được lớn hơn total_copies")

        book = Book(
            isbn=payload.isbn,
            title=payload.title,
            author=payload.author,
            available_copies=avail,
            total_copies=payload.total_copies
        )
        return BookRepository.create(db, book)

    @staticmethod
    def update_book(db: Session, book_id: int, payload: BookUpdate) -> Book:
        book = BookRepository.get_by_id(db, book_id)
        if not book:
            raise HTTPException(status_code=404, detail="Không tìm thấy sách")

        new_total = payload.total_copies if payload.total_copies is not None else book.total_copies
        new_avail = payload.available_copies if payload.available_copies is not None else book.available_copies
        if new_avail > new_total:
            raise HTTPException(status_code=400, detail="available_copies không được lớn hơn total_copies")

        if payload.title is not None:
            book.title = payload.title
        if payload.author is not None:
            book.author = payload.author
        book.total_copies = new_total
        book.available_copies = new_avail
        return BookRepository.update(db, book)

    @staticmethod
    def delete_book(db: Session, book_id: int) -> dict:
        book = BookRepository.get_by_id(db, book_id)
        if not book:
            raise HTTPException(status_code=404, detail="Không tìm thấy sách")
        if BookRepository.has_active_borrows(db, book_id):
            raise HTTPException(status_code=400, detail="Không thể xóa sách đang có phiếu mượn chưa trả")
        BookRepository.delete(db, book)
        return {"message": f"Đã xóa sách ID={book_id}"}

    @staticmethod
    def search_books(db: Session, title: Optional[str], author: Optional[str]):
        return BookRepository.search(db, title, author)