from sqlalchemy import select, text
from sqlalchemy.orm import Session

from .config import get_settings
from .database import Base, engine
from .models import PanelAdminUser
from .security import get_password_hash


def init_database() -> None:
    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS sync_claw_cloud"))
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        _ensure_default_admin(db)
        db.commit()


def _ensure_default_admin(db: Session) -> None:
    settings = get_settings()
    existing = db.scalar(select(PanelAdminUser).where(PanelAdminUser.username == settings.default_admin_username))
    if existing:
        return
    admin = PanelAdminUser(
        username=settings.default_admin_username,
        password_hash=get_password_hash(settings.default_admin_password),
        display_name=settings.default_admin_display_name,
        is_active=True,
    )
    db.add(admin)
