SECRET_KEY = "smart-library-btl03-secret-key-change-in-prod"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 120

MAX_BORROW_BOOKS = 3          # Giới hạn tối đa 3 cuốn đang mượn/chờ duyệt cùng lúc
DEFAULT_BORROW_DAYS = 14      # Mặc định mượn 14 ngày
FINE_PER_DAY = 5000           # Phạt 5.000đ mỗi ngày quá hạn
DATABASE_URL = "sqlite:///./smart_library.db"