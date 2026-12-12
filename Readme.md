# Smart Library API — Hệ thống quản lý thư viện & mượn trả sách số

> **Mã đề BTL-03** · Môn **Python nâng cao** · Nhóm 3 thành viên

Backend REST API quản lý **đầu sách**, **độc giả** và **quy trình mượn/trả sách**, tự động kiểm tra giới hạn mượn và **tự tính tiền phạt** khi trả sách quá hạn.

> ⚠️ Các dòng có biểu tượng ⚠️ là chỗ cần nhóm đối chiếu lại với code thực tế rồi sửa/xóa. Dùng `Ctrl + F` tìm "⚠️" để rà nhanh.

---

## Mục lục

1. [Mục tiêu & phạm vi](#1-mục-tiêu--phạm-vi)
2. [Công nghệ sử dụng](#2-công-nghệ-sử-dụng)
3. [Cấu trúc thư mục](#3-cấu-trúc-thư-mục)
4. [Kiến trúc phân tầng](#4-kiến-trúc-phân-tầng)
5. [Thiết kế cơ sở dữ liệu](#5-thiết-kế-cơ-sở-dữ-liệu)
6. [Phân quyền](#6-phân-quyền)
7. [Ràng buộc nghiệp vụ](#7-ràng-buộc-nghiệp-vụ)
8. [Luồng hoạt động chi tiết](#8-luồng-hoạt-động-chi-tiết)
9. [Danh sách API](#9-danh-sách-api)
10. [Cài đặt & chạy dự án](#10-cài-đặt--chạy-dự-án)
11. [Phân công công việc nhóm](#11-phân-công-công-việc-nhóm)

---

## 1. Mục tiêu & phạm vi

Hệ thống phục vụ hai nhóm người dùng:

| Vai trò | Việc được làm |
|---|---|
| **LIBRARIAN** (Thủ thư) | Quản lý danh mục đầu sách; duyệt phiếu mượn và xác nhận trả sách; xem danh sách độc giả đang mượn sách quá hạn |
| **READER** (Độc giả) | Tra cứu sách theo tên hoặc tác giả; đăng ký mượn sách; xem lịch sử mượn trả cá nhân |

---

## 2. Công nghệ sử dụng

> ⚠️ Đối chiếu với file `requirements.txt` rồi sửa danh sách cho đúng.

| Thành phần | Công nghệ |
|---|---|
| Ngôn ngữ | Python 3 |
| Web framework | FastAPI (chạy bằng Uvicorn) |
| ORM | SQLAlchemy |
| Cơ sở dữ liệu | SQLite (file `smart_library.db`) |
| Validate dữ liệu | Pydantic (thư mục `schemas/`) |
| Bảo mật | Băm mật khẩu + token đăng nhập (file `core/security.py`) |

---

## 3. Cấu trúc thư mục

```
smart_library_api/
├── app/
│   ├── main.py                  # Điểm khởi động: tạo app, gắn các router
│   ├── core/
│   │   ├── config.py            # Cấu hình: tên DB, khóa bí mật, tiền phạt/ngày, số sách tối đa...
│   │   ├── database.py          # Kết nối DB, tạo session, Base
│   │   └── security.py          # Băm/kiểm tra mật khẩu, tạo/giải mã token, kiểm tra quyền
│   ├── models/
│   │   └── entities.py          # 3 bảng: User, Book, BorrowRecord (SQLAlchemy)
│   ├── repositories/            # Tầng truy cập dữ liệu (chỉ nói chuyện với DB)
│   │   ├── user_book_repo.py    # Truy vấn User + Book
│   │   └── borrow_repo.py       # Truy vấn BorrowRecord
│   ├── services/                # Tầng nghiệp vụ (chứa luật của hệ thống)
│   │   ├── user_book_service.py # Nghiệp vụ người dùng + sách
│   │   └── borrow_service.py    # Nghiệp vụ mượn / trả / tính phạt
│   ├── schemas/                 # Định dạng dữ liệu vào/ra của API (Pydantic)
│   │   ├── user_book.py
│   │   └── borrow.py
│   └── routers/                 # Tầng API: nhận request, trả response
│       ├── auth_users.py        # Đăng ký, đăng nhập, thông tin người dùng
│       ├── books.py             # Quản lý & tra cứu sách
│       └── borrows.py           # Mượn, trả, lịch sử, danh sách quá hạn
├── seed.py                      # Tạo dữ liệu mẫu (tài khoản, sách)
├── smart_library.db             # CSDL SQLite (sinh ra khi chạy)
├── requirements.txt             # Danh sách thư viện
└── venv/                        # Môi trường ảo (không đưa lên git)
```

> ⚠️ Nếu ngoài thư mục `smart_library_api/` còn các file lẻ `database.py`, `entities.py`, `requirements.txt` (bản sao cũ), hãy xóa hoặc ghi rõ là file thừa để tránh nhầm khi chấm bài.

---

## 4. Kiến trúc phân tầng

Dự án chia theo **mô hình nhiều tầng** — mỗi tầng chỉ làm một việc và chỉ gọi tầng ngay bên dưới nó.

```mermaid
flowchart LR
    C["Client / Swagger UI"] -->|"HTTP + JSON"| R["routers"]
    R -->|"kiểm tra dữ liệu bằng"| SC["schemas"]
    R --> S["services"]
    S --> RP["repositories"]
    RP --> M["models / entities"]
    M --> DB[("smart_library.db")]
    CORE["core: config, database, security"] -.-> R
    CORE -.-> S
    CORE -.-> RP
```

| Tầng | Thư mục | Nhiệm vụ | Không được làm |
|---|---|---|---|
| **Router** | `routers/` | Nhận request, kiểm tra đăng nhập và quyền, gọi service, trả response | Không viết luật nghiệp vụ, không truy vấn DB trực tiếp |
| **Schema** | `schemas/` | Quy định dữ liệu gửi lên / trả về (kiểu, độ dài, bắt buộc hay không) | Không chứa logic |
| **Service** | `services/` | **Toàn bộ luật nghiệp vụ**: giới hạn 3 cuốn, kiểm tra tồn kho, tính phạt | Không viết câu truy vấn SQL/ORM trực tiếp |
| **Repository** | `repositories/` | Thêm, sửa, xóa, truy vấn dữ liệu | Không chứa luật nghiệp vụ |
| **Model** | `models/entities.py` | Ánh xạ bảng trong CSDL thành class Python | — |
| **Core** | `core/` | Cấu hình, kết nối DB, bảo mật dùng chung | — |

**Vì sao chia như vậy?** Khi đổi luật (ví dụ tăng giới hạn mượn từ 3 lên 5) chỉ sửa ở `services/`; khi đổi CSDL chỉ sửa ở `repositories/`; code dễ đọc, dễ chia việc cho nhiều người, dễ kiểm thử.

---

## 5. Thiết kế cơ sở dữ liệu

Tối thiểu **3 bảng** theo đề bài:

### Users
| Cột | Mô tả |
|---|---|
| `id` | Khóa chính |
| `student_code` | Mã sinh viên / mã độc giả — **duy nhất** (dùng để đăng nhập) |
| `full_name` | Họ tên |
| `hashed_password` | Mật khẩu **đã băm** (không bao giờ lưu mật khẩu gốc) |
| `role` | `LIBRARIAN` hoặc `READER` |

### Books
| Cột | Mô tả |
|---|---|
| `id` | Khóa chính |
| `isbn` | Mã ISBN — **duy nhất** |
| `title` | Tên sách |
| `author` | Tác giả |
| `available_copies` | Số bản **đang có sẵn** trên kệ |
| `total_copies` | Tổng số bản của thư viện |

### BorrowRecords
| Cột | Mô tả |
|---|---|
| `id` | Khóa chính |
| `user_id` | Khóa ngoại → `Users.id` (ai mượn) |
| `book_id` | Khóa ngoại → `Books.id` (mượn cuốn nào) |
| `borrow_date` | Ngày mượn |
| `due_date` | Hạn trả |
| `return_date` | Ngày trả thực tế — **`NULL` nghĩa là chưa trả** |
| `fine_amount` | Tiền phạt (0 nếu trả đúng hạn) |

```mermaid
erDiagram
    USERS ||--o{ BORROW_RECORDS : "mượn"
    BOOKS ||--o{ BORROW_RECORDS : "được mượn"
    USERS {
        int id PK
        string student_code UK
        string full_name
        string hashed_password
        string role
    }
    BOOKS {
        int id PK
        string isbn UK
        string title
        string author
        int available_copies
        int total_copies
    }
    BORROW_RECORDS {
        int id PK
        int user_id FK
        int book_id FK
        date borrow_date
        date due_date
        date return_date
        int fine_amount
    }
```

**Quan hệ:** một độc giả có nhiều phiếu mượn; một đầu sách xuất hiện trong nhiều phiếu mượn. `BorrowRecords` là bảng trung gian nối `Users` và `Books` (quan hệ nhiều-nhiều).

---

## 6. Phân quyền

Quy trình: **đăng nhập → nhận token → gửi kèm token ở mọi request sau** → hệ thống đọc token để biết bạn là ai và vai trò gì.

| Chức năng | READER | LIBRARIAN |
|---|:---:|:---:|
| Đăng ký / đăng nhập | ✅ | ✅ |
| Tra cứu sách theo tên / tác giả | ✅ | ✅ |
| Thêm / sửa / xóa đầu sách | ❌ | ✅ |
| Đăng ký mượn sách | ✅ | — |
| Xem lịch sử mượn của **chính mình** | ✅ | — |
| Duyệt phiếu mượn, xác nhận trả sách | ❌ | ✅ |
| Xem danh sách độc giả quá hạn | ❌ | ✅ |

> ⚠️ Sửa bảng trên nếu code của nhóm phân quyền khác.

Request sai quyền sẽ bị từ chối với mã **403 Forbidden**; chưa đăng nhập hoặc token sai sẽ bị **401 Unauthorized**.

---

## 7. Ràng buộc nghiệp vụ

| # | Quy tắc | Nơi xử lý |
|---|---|---|
| 1 | Mỗi độc giả chỉ được mượn **tối đa 3 cuốn cùng lúc** (đếm các phiếu có `return_date` rỗng) | `borrow_service.py` |
| 2 | **Không cho mượn** khi `available_copies == 0` | `borrow_service.py` |
| 3 | Mượn thành công → `available_copies` **giảm 1**; trả sách → **tăng 1** | `borrow_service.py` |
| 4 | Trả muộn hơn `due_date` → tự tính phạt: **số ngày trễ × 5.000đ** | `borrow_service.py` |
| 5 | `student_code` và `isbn` phải **duy nhất** | `models/entities.py` + service |
| 6 | Mật khẩu luôn được **băm** trước khi lưu | `core/security.py` |

**Công thức tính phạt:**

```
số_ngày_trễ = max(0, return_date − due_date)   # tính theo ngày
fine_amount = số_ngày_trễ × 5.000đ              # trả đúng hạn → 0đ
```

> ⚠️ Ghi rõ thời hạn mượn mặc định (ví dụ 14 ngày) và nơi cấu hình mức phạt (`config.py`) theo code thực tế.

---

## 8. Luồng hoạt động chi tiết

### 8.1. Khởi động hệ thống
1. Chạy `uvicorn app.main:app --reload`.
2. `main.py` tạo ứng dụng, kết nối CSDL qua `core/database.py` (tạo các bảng nếu chưa có) và **gắn 3 router**: `auth_users`, `books`, `borrows`.
3. (Tùy chọn) chạy `python seed.py` để nạp sẵn tài khoản thủ thư, độc giả và một số đầu sách mẫu.
4. Mở `http://127.0.0.1:8000/docs` để thử API bằng Swagger UI.

### 8.2. Đăng ký & đăng nhập
1. Người dùng gửi `student_code`, `full_name`, mật khẩu → router nhận, schema kiểm tra định dạng.
2. Service kiểm tra `student_code` chưa tồn tại, gọi `security.py` **băm mật khẩu**, repository lưu vào bảng `Users`.
3. Khi đăng nhập: service lấy user theo `student_code`, so mật khẩu với bản băm → đúng thì tạo **token** trả về.
4. Các request sau gửi kèm token; router giải mã token để biết người dùng hiện tại và vai trò.

### 8.3. Thủ thư quản lý đầu sách
1. Thủ thư gửi request thêm/sửa/xóa sách (kèm token).
2. Router kiểm tra vai trò là `LIBRARIAN`, nếu không → 403.
3. Service kiểm tra ISBN không trùng, `available_copies` không vượt `total_copies`, rồi gọi repository ghi vào bảng `Books`.

### 8.4. Độc giả tra cứu sách
1. Độc giả gửi từ khóa tìm theo **tên sách hoặc tác giả**.
2. Repository truy vấn `Books` với điều kiện khớp một phần (không phân biệt hoa thường) → trả danh sách sách kèm số bản còn lại.

### 8.5. Mượn sách

```mermaid
sequenceDiagram
    participant R as Độc giả
    participant RT as Router borrows
    participant S as BorrowService
    participant RP as Repository
    R->>RT: Gửi yêu cầu mượn kèm book_id và token
    RT->>RT: Xác thực token, lấy người dùng hiện tại
    RT->>S: borrow_book(user, book_id)
    S->>RP: Lấy sách theo id
    S->>S: Còn sách không? available_copies lớn hơn 0
    S->>RP: Đếm số sách người này đang mượn chưa trả
    S->>S: Đang mượn nhỏ hơn 3 cuốn?
    S->>RP: Tạo BorrowRecord và giảm available_copies đi 1
    S-->>RT: Phiếu mượn vừa tạo
    RT-->>R: 201 Created
```

Nếu vi phạm ràng buộc (hết sách hoặc đã đủ 3 cuốn) → service ném lỗi nghiệp vụ, router trả mã lỗi **400** kèm thông báo rõ ràng, **không ghi gì vào DB**.

> ⚠️ Đối chiếu bước "duyệt phiếu mượn": phiếu được tạo ngay khi độc giả đăng ký, hay chờ thủ thư duyệt rồi mới trừ `available_copies`? Ghi đúng theo code của nhóm.

### 8.6. Trả sách & tính phạt
1. Thủ thư xác nhận trả sách cho một phiếu mượn.
2. Service lấy phiếu, kiểm tra **chưa được trả** trước đó (tránh trả hai lần).
3. Gán `return_date` = ngày hiện tại.
4. Nếu `return_date > due_date` → `fine_amount = số ngày trễ × 5.000`; ngược lại `fine_amount = 0`.
5. Tăng `available_copies` của sách lên 1, lưu lại phiếu và trả kết quả (kèm số tiền phạt).

### 8.7. Danh sách độc giả quá hạn (thủ thư)
Service lọc các phiếu có `return_date` rỗng **và** `due_date` nhỏ hơn ngày hôm nay, kèm thông tin độc giả và sách, trả về cho thủ thư.

### 8.8. Lịch sử mượn trả cá nhân (độc giả)
Service lấy toàn bộ phiếu của **đúng người đang đăng nhập** (theo `user_id` trong token) — độc giả không thể xem lịch sử của người khác.

---

## 9. Danh sách API

> ⚠️ Đường dẫn dưới đây là dự kiến theo tên router. Mở `http://127.0.0.1:8000/docs` đối chiếu và sửa cho khớp.

| Nhóm | Phương thức | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|---|
| Auth | POST | `/auth/register` | Công khai | Đăng ký tài khoản |
| Auth | POST | `/auth/login` | Công khai | Đăng nhập, nhận token |
| Auth | GET | `/users/me` | Đã đăng nhập | Thông tin tài khoản hiện tại |
| Books | GET | `/books` | Đã đăng nhập | Tra cứu sách theo tên / tác giả |
| Books | POST | `/books` | LIBRARIAN | Thêm đầu sách |
| Books | PUT | `/books/{id}` | LIBRARIAN | Sửa đầu sách |
| Books | DELETE | `/books/{id}` | LIBRARIAN | Xóa đầu sách |
| Borrows | POST | `/borrows` | READER | Đăng ký mượn sách |
| Borrows | POST | `/borrows/{id}/return` | LIBRARIAN | Xác nhận trả sách, tính phạt |
| Borrows | GET | `/borrows/me` | READER | Lịch sử mượn trả cá nhân |
| Borrows | GET | `/borrows/overdue` | LIBRARIAN | Danh sách độc giả quá hạn |

---

## 10. Cài đặt & chạy dự án

```bash
# 1. Vào thư mục dự án
cd smart_library_api

# 2. Tạo và kích hoạt môi trường ảo
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# 3. Cài thư viện
pip install -r requirements.txt

# 4. (Tùy chọn) Nạp dữ liệu mẫu
python seed.py

# 5. Chạy server
uvicorn app.main:app --reload
```

- Swagger UI: http://127.0.0.1:8000/docs
- Để thử API có quyền: bấm **Authorize** trên Swagger, đăng nhập bằng tài khoản mẫu bên dưới.

**Tài khoản mẫu** (do `seed.py` tạo):

> ⚠️ Điền đúng theo `seed.py`.

| Vai trò | student_code | Mật khẩu |
|---|---|---|
| LIBRARIAN | `[điền]` | `[điền]` |
| READER | `[điền]` | `[điền]` |

---

## 11. Phân công công việc nhóm

> ⚠️ Phần này chia theo cấu trúc code (mỗi người một "lát cắt" dọc, gồm repo → service → schema → router). Thay `[Họ tên – MSSV]` bằng tên thật và chỉnh lại nếu thực tế nhóm chia khác.

| Thành viên | Vai trò | Phụ trách chính |
|---|---|---|
| **Thành viên 1** — [Họ tên – MSSV] | Nền tảng & Bảo mật | `core/`, `models/entities.py`, `main.py`, `seed.py`, `routers/auth_users.py` |
| **Thành viên 2** — [Họ tên – MSSV] | Người dùng & Danh mục sách | `repositories/user_book_repo.py`, `services/user_book_service.py`, `schemas/user_book.py`, `routers/books.py` |
| **Thành viên 3** — [Họ tên – MSSV] | Mượn / Trả / Tiền phạt | `repositories/borrow_repo.py`, `services/borrow_service.py`, `schemas/borrow.py`, `routers/borrows.py` |

### 👤 Thành viên 1 — Nền tảng, CSDL & Xác thực

**Mục tiêu:** dựng "bộ khung" để hai bạn còn lại có chỗ cắm code vào.

**Công việc:**
- **Thiết kế CSDL** trong `models/entities.py`: định nghĩa 3 bảng `User`, `Book`, `BorrowRecord`, các ràng buộc `unique` (`student_code`, `isbn`), khóa ngoại và quan hệ giữa các bảng.
- **`core/database.py`:** tạo engine kết nối SQLite, session cho mỗi request, class `Base`.
- **`core/config.py`:** gom các hằng số cấu hình (đường dẫn DB, khóa bí mật, thời hạn token, mức phạt/ngày, số sách tối đa...).
- **`core/security.py`:** băm và kiểm tra mật khẩu; tạo và giải mã token; hàm kiểm tra vai trò (chỉ `LIBRARIAN` mới vào được một số API).
- **`routers/auth_users.py`:** API đăng ký, đăng nhập, xem thông tin tài khoản.
- **`main.py`:** khởi tạo ứng dụng, tạo bảng, gắn các router.
- **`seed.py`:** tạo dữ liệu mẫu để demo.

**Cần nắm để trả lời khi vấn đáp:**
- Vì sao phải **băm** mật khẩu thay vì lưu thẳng? Đăng nhập kiểm tra mật khẩu bằng cách nào?
- Token là gì, nằm trong request ở đâu, hệ thống biết người dùng là ai và vai trò gì thế nào?
- Session DB được tạo và đóng ở đâu cho mỗi request?
- Quan hệ giữa 3 bảng và khóa ngoại hoạt động ra sao?

### 👤 Thành viên 2 — Người dùng & Danh mục sách

**Mục tiêu:** hoàn thiện nghiệp vụ quản lý đầu sách (thủ thư) và tra cứu sách (độc giả).

**Công việc:**
- **`repositories/user_book_repo.py`:** các hàm truy vấn user theo `student_code`/`id`; thêm, sửa, xóa, lấy sách; **tìm sách theo tên hoặc tác giả**.
- **`services/user_book_service.py`:** luật nghiệp vụ — ISBN không được trùng, `available_copies` không được vượt `total_copies`, không xóa sách đang có người mượn, báo lỗi khi không tìm thấy.
- **`schemas/user_book.py`:** các schema vào/ra cho user và sách (tạo mới, cập nhật, hiển thị — **không** trả `hashed_password` ra ngoài).
- **`routers/books.py`:** API CRUD sách cho thủ thư và API tra cứu cho mọi người dùng đã đăng nhập.

**Cần nắm để trả lời khi vấn đáp:**
- Vì sao tách repository khỏi service? Ví dụ cụ thể trong code.
- Tra cứu "theo tên hoặc tác giả" được viết bằng câu truy vấn nào (so khớp một phần, không phân biệt hoa thường)?
- Schema dùng để làm gì, vì sao schema trả về khác schema nhận vào?
- Khi thêm sách trùng ISBN thì hệ thống phản hồi thế nào?

### 👤 Thành viên 3 — Mượn, Trả & Tính tiền phạt (lõi nghiệp vụ)

**Mục tiêu:** hiện thực hóa các ràng buộc nghiệp vụ quan trọng nhất của đề bài.

**Công việc:**
- **`repositories/borrow_repo.py`:** tạo phiếu mượn; đếm số sách độc giả **đang mượn** (phiếu chưa có `return_date`); lấy lịch sử theo người dùng; lấy các phiếu quá hạn.
- **`services/borrow_service.py`:**
  - **Mượn sách:** kiểm tra `available_copies > 0` → kiểm tra độc giả đang mượn **dưới 3 cuốn** → tạo phiếu, đặt `due_date`, giảm `available_copies`.
  - **Trả sách:** gán `return_date`, **tính phạt** `số ngày trễ × 5.000đ`, tăng lại `available_copies`.
  - **Danh sách quá hạn** cho thủ thư và **lịch sử cá nhân** cho độc giả.
- **`schemas/borrow.py`:** schema tạo phiếu và hiển thị phiếu (gồm `fine_amount`, `due_date`, `return_date`).
- **`routers/borrows.py`:** API mượn, trả, lịch sử, quá hạn; kiểm tra đúng vai trò cho từng API.

**Cần nắm để trả lời khi vấn đáp:**
- Giải thích từng bước khi mượn sách và thứ tự kiểm tra các điều kiện.
- Vì sao chỉ ghi vào DB **sau khi** mọi kiểm tra đã qua? Điều gì xảy ra nếu bước giảm `available_copies` thất bại giữa chừng (giao dịch / rollback)?
- Công thức tính phạt, trường hợp trả đúng hạn, trả trễ 1 ngày, trả trễ nhiều ngày.
- Làm sao biết một phiếu "đang mượn" hay "đã trả"?
- Chống trả sách hai lần cho cùng một phiếu bằng cách nào?

### 🤝 Công việc chung của cả nhóm
- Thống nhất cấu trúc thư mục và quy ước đặt tên trước khi code.
- Review chéo code của nhau, cùng chạy thử toàn bộ luồng trên Swagger: **đăng nhập → tra sách → mượn → trả muộn → kiểm tra tiền phạt**.
- Cùng chuẩn bị bản demo và phần báo cáo.

---

## Gợi ý kịch bản demo (5 phút)

1. Chạy `seed.py`, khởi động server, mở `/docs`.
2. Đăng nhập **thủ thư** → thêm một đầu sách mới.
3. Đăng nhập **độc giả** → tra cứu sách theo tên → mượn sách.
4. Mượn đủ 3 cuốn rồi mượn cuốn thứ 4 → hệ thống **từ chối**.
5. Mượn cuốn có `available_copies = 0` → hệ thống **từ chối**.
6. Thủ thư xem **danh sách quá hạn**, xác nhận **trả muộn** → thấy `fine_amount` tự tính.
7. Độc giả xem **lịch sử mượn trả** của mình.
