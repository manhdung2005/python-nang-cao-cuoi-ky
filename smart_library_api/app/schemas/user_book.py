from typing import Optional
from pydantic import BaseModel, Field

class UserRegister(BaseModel):
    student_code: str = Field(..., min_length=3, max_length=30, examples=["SV202405"])
    full_name: str = Field(..., min_length=2, max_length=120, examples=["Phạm Văn An"])
    password: str = Field(..., min_length=6, examples=["MatKhau@123"])

class UserLogin(BaseModel):
    student_code: str
    password: str

class UserOut(BaseModel):
    id: int
    student_code: str
    full_name: str
    role: str

    class Config:
        from_attributes = True

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class BookCreate(BaseModel):
    isbn: str = Field(..., min_length=3, max_length=30)
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(..., min_length=1, max_length=120)
    total_copies: int = Field(..., ge=1)
    available_copies: Optional[int] = Field(default=None, ge=0)

class BookUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    author: Optional[str] = Field(default=None, min_length=1, max_length=120)
    total_copies: Optional[int] = Field(default=None, ge=1)
    available_copies: Optional[int] = Field(default=None, ge=0)

class BookOut(BaseModel):
    id: int
    isbn: str
    title: str
    author: str
    available_copies: int
    total_copies: int

    class Config:
        from_attributes = True