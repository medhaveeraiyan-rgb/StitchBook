import uuid

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.security import decode_access_token
from app.crud.tailor import get_tailor_by_id
from app.models.tailor import Tailor

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_tailor(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Tailor:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception

    tailor_id_str = payload.get("sub")
    if tailor_id_str is None:
        raise credentials_exception

    try:
        tailor_id = uuid.UUID(tailor_id_str)
    except ValueError:
        raise credentials_exception

    tailor = get_tailor_by_id(db, tailor_id)
    if tailor is None:
        raise credentials_exception

    return tailor