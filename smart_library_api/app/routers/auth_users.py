from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, require_librarian
from app.models.entities import User
from app.schemas.user_book import UserRegister, UserLogin, UserOut, TokenOut
from app.services.user_book_service import AuthService
from app.repositories.user_book_repo import UserRepository

router = APIRouter(prefix="/api/v1", tags=["Auth & Users"])

@router.post("/auth/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    return AuthService.register(db, payload)

@router.post("/auth/login", response_model=TokenOut)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    return AuthService.login(db, payload)

@router.get("/users/me", response_model=UserOut)
def read_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/users/", response_model=List[UserOut])
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_librarian)
):
    return UserRepository.get_all(db)