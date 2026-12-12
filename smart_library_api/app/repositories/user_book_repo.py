from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.entities import User, Book, BorrowRecord

class UserRepository:
    @staticmethod
    def get_by_student_code(db: Session, student_code: str) -> Optional[User]:
        return db.query(User).filter(User.student_code == student_code).first()

    @staticmethod
    def get_all(db: Session) -> List[User]:
        return db.query(User).all()

    @staticmethod
    def create(db: Session, user: User) -> User:
        db.add(user)
        db.commit()
        db.refresh(user)
        return user


class BookRepository:
    @staticmethod
    def get_by_id(db: Session, book_id: int) -> Optional[Book]:
        return db.query(Book).filter(Book.id == book_id).first()

    @staticmethod
    def get_by_isbn(db: Session, isbn: str) -> Optional[Book]:
        return db.query(Book).filter(Book.isbn == isbn).first()

    @staticmethod
    def get_all(db: Session) -> List[Book]:
        return db.query(Book).all()

    @staticmethod
    def search(db: Session, title: Optional[str], author: Optional[str]) -> List[Book]:
        query = db.query(Book)
        if title:
            query = query.filter(Book.title.ilike(f"%{title.strip()}%"))
        if author:
            query = query.filter(Book.author.ilike(f"%{author.strip()}%"))
        return query.all()

    @staticmethod
    def has_active_borrows(db: Session, book_id: int) -> bool:
        return db.query(BorrowRecord).filter(
            BorrowRecord.book_id == book_id,
            BorrowRecord.return_date.is_(None)
        ).first() is not None

    @staticmethod
    def create(db: Session, book: Book) -> Book:
        db.add(book)
        db.commit()
        db.refresh(book)
        return book

    @staticmethod
    def update(db: Session, book: Book) -> Book:
        db.commit()
        db.refresh(book)
        return book

    @staticmethod
    def delete(db: Session, book: Book) -> None:
        db.delete(book)
        db.commit()