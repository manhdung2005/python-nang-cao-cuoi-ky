from sqlalchemy import Column, Integer, String, Date, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from app.core.database import Base

class User(Base):
    __tablename__ = "Users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    student_code = Column(String(30), unique=True, nullable=False, index=True)
    full_name = Column(String(120), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="READER")  # LIBRARIAN | READER

    borrow_records = relationship("BorrowRecord", back_populates="user")


class Book(Base):
    __tablename__ = "Books"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    isbn = Column(String(30), unique=True, nullable=False, index=True)
    title = Column(String(200), nullable=False, index=True)
    author = Column(String(120), nullable=False, index=True)
    available_copies = Column(Integer, nullable=False)
    total_copies = Column(Integer, nullable=False)

    __table_args__ = (
        CheckConstraint("available_copies >= 0", name="check_available_non_negative"),
        CheckConstraint("total_copies >= available_copies", name="check_total_ge_available"),
    )

    borrow_records = relationship("BorrowRecord", back_populates="book")


class BorrowRecord(Base):
    __tablename__ = "BorrowRecords"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("Users.id"), nullable=False)
    book_id = Column(Integer, ForeignKey("Books.id"), nullable=False)
    borrow_date = Column(Date, nullable=True)   # None = đang chờ thủ thư duyệt
    due_date = Column(Date, nullable=True)
    return_date = Column(Date, nullable=True)   # None = chưa trả
    fine_amount = Column(Integer, nullable=False, default=0)

    user = relationship("User", back_populates="borrow_records")
    book = relationship("Book", back_populates="borrow_records")