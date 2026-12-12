from datetime import date, timedelta
from app.core.database import Base, engine, SessionLocal
from app.models.entities import User, Book, BorrowRecord
from app.core.security import hash_password

def run_seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(User).count() > 0:
            print("Dữ liệu mẫu đã tồn tại, bỏ qua bước seed.")
            return

        librarian = User(
            student_code="LIB001",
            full_name="Nguyễn Thị Lan",
            hashed_password=hash_password("Admin@123"),
            role="LIBRARIAN"
        )
        reader1 = User(
            student_code="SV202401",
            full_name="Trần Minh Quân",
            hashed_password=hash_password("Reader@123"),
            role="READER"
        )
        reader2 = User(
            student_code="SV202402",
            full_name="Lê Thu Hà",
            hashed_password=hash_password("Reader@123"),
            role="READER"
        )
        db.add_all([librarian, reader1, reader2])
        db.flush()

        b1 = Book(isbn="978-604-001", title="Clean Code", author="Robert C. Martin", available_copies=2, total_copies=3)
        b2 = Book(isbn="978-604-002", title="Fluent Python", author="Luciano Ramalho", available_copies=1, total_copies=1)
        b3 = Book(isbn="978-604-003", title="Designing Data-Intensive Applications", author="Martin Kleppmann", available_copies=0, total_copies=2)
        b4 = Book(isbn="978-604-004", title="Python Crash Course", author="Eric Matthes", available_copies=4, total_copies=4)
        db.add_all([b1, b2, b3, b4])
        db.flush()

        # Tạo sẵn 1 phiếu quá hạn cho SV202401 để test API /overdue ngay
        overdue_record = BorrowRecord(
            user_id=reader1.id,
            book_id=b1.id,
            borrow_date=date.today() - timedelta(days=18),
            due_date=date.today() - timedelta(days=4),
            return_date=None,
            fine_amount=0
        )
        db.add(overdue_record)
        db.commit()
        print("Khởi tạo dữ liệu mẫu thành công! (LIB001 / Admin@123 | SV202401 / Reader@123)")
    finally:
        db.close()

if __name__ == "__main__":
    run_seed()