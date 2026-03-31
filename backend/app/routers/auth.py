from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import PanelAdminUser, PanelUser
from ..schemas import LoginRequest, TokenResponse, UserSummary
from ..security import create_access_token, verify_password
from ..deps import get_current_auth


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    if payload.login_type == "admin":
        user = db.scalar(select(PanelAdminUser).where(PanelAdminUser.username == payload.username))
        role = "admin"
    else:
        user = db.scalar(select(PanelUser).where(PanelUser.username == payload.username))
        role = "user"

    if not user or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    return TokenResponse(
        access_token=create_access_token(subject=user.username, role=role),
        role=role,
    )


@router.get("/me", response_model=UserSummary)
def me(auth: dict = Depends(get_current_auth), db: Session = Depends(get_db)) -> UserSummary:
    if auth.get("role") == "admin":
        user = db.scalar(select(PanelAdminUser).where(PanelAdminUser.username == auth["sub"]))
        if not user:
            raise HTTPException(status_code=404, detail="Admin not found")
        return UserSummary(
            id=user.id,
            username=user.username,
            display_name=user.display_name,
            is_active=user.is_active,
            role="admin",
        )

    user = db.scalar(select(PanelUser).where(PanelUser.username == auth["sub"]))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserSummary(
        id=user.id,
        username=user.username,
        display_name=user.display_name,
        is_active=user.is_active,
        role="user",
        account_id=user.account_id,
    )
