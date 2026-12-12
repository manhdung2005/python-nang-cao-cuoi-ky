from fastapi import FastAPI
from app.core.database import Base, engine
from app.routers import auth_users, books, borrows

# Tự động tạo 3 bảng Users, Books, BorrowRecords nếu chưa tồn tại
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Smart Library API (BTL-03)",
    description="Hệ thống quản lý thư viện và mượn trả sách số",
    version="1.0.0"
)

app.include_router(auth_users.router)
app.include_router(books.router)
app.include_router(borrows.router)

@app.get("/")
def root():
    return {"message": "Smart Library API đang hoạt động! Truy cập /docs để kiểm thử."}