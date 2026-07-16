from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.tailor import TailorCreate, TailorOut, Token
from app.crud.tailor import create_tailor, get_tailor_by_email
from app.core.security import verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/signup", response_model=TailorOut, status_code=status.HTTP_201_CREATED)
def signup(tailor_in: TailorCreate, db: Session = Depends(get_db)):
    existing_tailor = get_tailor_by_email(db, tailor_in.email)
    if existing_tailor is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A tailor with this email already exists",
        )

    new_tailor = create_tailor(db, tailor_in)
    return new_tailor


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    tailor = get_tailor_by_email(db, form_data.username)

    if tailor is None or not verify_password(form_data.password, tailor.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": str(tailor.id)})
    return Token(access_token=access_token, token_type="bearer")