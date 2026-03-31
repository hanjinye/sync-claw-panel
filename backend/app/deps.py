from typing import Literal

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db
from .models import PanelAdminUser, PanelUser
from .security import decode_token


bearer_scheme = HTTPBearer(auto_error=True)


def get_current_auth(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> dict:
    try:
        return decode_token(credentials.credentials)
    except InvalidTokenError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc


def require_admin(
    auth: dict = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> PanelAdminUser:
    if auth.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    user = db.scalar(select(PanelAdminUser).where(PanelAdminUser.username == auth.get("sub")))
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Admin not found or disabled")
    return user


def require_user(
    auth: dict = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> PanelUser:
    if auth.get("role") != "user":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User access required")
    user = db.scalar(select(PanelUser).where(PanelUser.username == auth.get("sub")))
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or disabled")
    return user


def role_label(role: Literal["admin", "user"]) -> str:
    return role
