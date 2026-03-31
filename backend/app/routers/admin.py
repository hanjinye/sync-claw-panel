from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import require_admin
from ..models import PanelAdminUser, PanelUser
from ..query_service import (
    fetch_conversations,
    fetch_memories,
    fetch_profile_documents,
    fetch_profile_sync_events,
    fetch_recent_rows,
    fetch_scalar,
)
from ..schemas import (
    CreateAdminRequest,
    CreateManualTaskRequest,
    CreatePanelUserRequest,
    CreateScheduledTaskRequest,
    DashboardCard,
    DashboardResponse,
    PaginatedResponse,
    UpdateManualTaskRequest,
    UpdateAdminRequest,
    UpdatePanelUserRequest,
    UserSummary,
)
from ..security import get_password_hash
from ..task_store import (
    create_manual_task,
    create_scheduled_task,
    list_manual_tasks,
    list_scheduled_tasks,
    update_manual_task,
)


router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/dashboard", response_model=DashboardResponse)
def dashboard(
    _: PanelAdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> DashboardResponse:
    cards = [
        DashboardCard(label="用户数", value=fetch_scalar(db, "SELECT COUNT(*) FROM sync_claw_cloud.panel_users")),
        DashboardCard(label="管理员数", value=fetch_scalar(db, "SELECT COUNT(*) FROM sync_claw_cloud.panel_admin_users")),
        DashboardCard(label="记忆条目", value=fetch_scalar(db, "SELECT COUNT(*) FROM sync_claw_cloud.memories")),
        DashboardCard(label="消息记录", value=fetch_scalar(db, "SELECT COUNT(*) FROM sync_claw_cloud.conversation_turns")),
        DashboardCard(label="Profile 文档", value=fetch_scalar(db, "SELECT COUNT(*) FROM sync_claw_cloud.profile_documents")),
        DashboardCard(label="同步事件", value=fetch_scalar(db, "SELECT COUNT(*) FROM sync_claw_cloud.profile_sync_events")),
    ]
    recent_conversations = fetch_recent_rows(
        db,
        """
        SELECT id, participant, account_id, channel_id, question, reply, created_at
        FROM sync_claw_cloud.conversation_turns
        ORDER BY created_at DESC, id DESC
        LIMIT 8
        """,
    )
    recent_sync_events = fetch_recent_rows(
        db,
        """
        SELECT id, doc_key, logical_name, local_action, has_conflict, pushed, created_at
        FROM sync_claw_cloud.profile_sync_events
        ORDER BY created_at DESC, id DESC
        LIMIT 8
        """,
    )
    return DashboardResponse(
        cards=cards,
        recent_conversations=recent_conversations,
        recent_sync_events=recent_sync_events,
    )


@router.get("/users", response_model=list[UserSummary])
def list_users(
    _: PanelAdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[UserSummary]:
    users = db.scalars(select(PanelUser).order_by(PanelUser.id.desc())).all()
    return [
        UserSummary(
            id=user.id,
            username=user.username,
            display_name=user.display_name,
            is_active=user.is_active,
            role="user",
            account_id=user.account_id,
        )
        for user in users
    ]


@router.post("/users", response_model=UserSummary, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: CreatePanelUserRequest,
    _: PanelAdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> UserSummary:
    user = PanelUser(
        username=payload.username,
        password_hash=get_password_hash(payload.password),
        display_name=payload.display_name,
        account_id=payload.account_id,
        is_active=True,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail="Username or account_id already exists") from exc
    db.refresh(user)
    return UserSummary(
        id=user.id,
        username=user.username,
        display_name=user.display_name,
        is_active=user.is_active,
        role="user",
        account_id=user.account_id,
    )


@router.patch("/users/{user_id}", response_model=UserSummary)
def update_user(
    user_id: int,
    payload: UpdatePanelUserRequest,
    _: PanelAdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> UserSummary:
    user = db.get(PanelUser, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if payload.display_name is not None:
        user.display_name = payload.display_name
    if payload.account_id is not None:
        user.account_id = payload.account_id
    if payload.password:
        user.password_hash = get_password_hash(payload.password)
    if payload.is_active is not None:
        user.is_active = payload.is_active
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail="Username or account_id already exists") from exc
    db.refresh(user)
    return UserSummary(
        id=user.id,
        username=user.username,
        display_name=user.display_name,
        is_active=user.is_active,
        role="user",
        account_id=user.account_id,
    )


@router.get("/admin-users", response_model=list[UserSummary])
def list_admin_users(
    _: PanelAdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[UserSummary]:
    admins = db.scalars(select(PanelAdminUser).order_by(PanelAdminUser.id.desc())).all()
    return [
        UserSummary(
            id=admin.id,
            username=admin.username,
            display_name=admin.display_name,
            is_active=admin.is_active,
            role="admin",
        )
        for admin in admins
    ]


@router.post("/admin-users", response_model=UserSummary, status_code=status.HTTP_201_CREATED)
def create_admin(
    payload: CreateAdminRequest,
    _: PanelAdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> UserSummary:
    admin = PanelAdminUser(
        username=payload.username,
        password_hash=get_password_hash(payload.password),
        display_name=payload.display_name,
        is_active=True,
    )
    db.add(admin)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail="Admin username already exists") from exc
    db.refresh(admin)
    return UserSummary(
        id=admin.id,
        username=admin.username,
        display_name=admin.display_name,
        is_active=admin.is_active,
        role="admin",
    )


@router.patch("/admin-users/{admin_id}", response_model=UserSummary)
def update_admin(
    admin_id: int,
    payload: UpdateAdminRequest,
    _: PanelAdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> UserSummary:
    admin = db.get(PanelAdminUser, admin_id)
    if not admin:
        raise HTTPException(status_code=404, detail="Admin not found")
    if payload.display_name is not None:
        admin.display_name = payload.display_name
    if payload.password:
        admin.password_hash = get_password_hash(payload.password)
    if payload.is_active is not None:
        admin.is_active = payload.is_active
    db.commit()
    db.refresh(admin)
    return UserSummary(
        id=admin.id,
        username=admin.username,
        display_name=admin.display_name,
        is_active=admin.is_active,
        role="admin",
    )


@router.get("/conversations", response_model=PaginatedResponse)
def admin_conversations(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    account_id: str | None = None,
    channel_id: str | None = None,
    agent_id: str | None = None,
    session_key: str | None = None,
    _: PanelAdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> PaginatedResponse:
    items, total = fetch_conversations(db, page, page_size, account_id, channel_id, agent_id, session_key)
    return PaginatedResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/memories", response_model=PaginatedResponse)
def admin_memories(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    category: str | None = None,
    scope: str | None = None,
    terminal: str | None = None,
    _: PanelAdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> PaginatedResponse:
    items, total = fetch_memories(db, page, page_size, category, scope, terminal)
    return PaginatedResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/profile-documents", response_model=PaginatedResponse)
def admin_profile_documents(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    doc_key: str | None = None,
    _: PanelAdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> PaginatedResponse:
    items, total = fetch_profile_documents(db, page, page_size, doc_key)
    return PaginatedResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/profile-sync-events", response_model=PaginatedResponse)
def admin_profile_sync_events(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    doc_key: str | None = None,
    has_conflict: bool | None = None,
    _: PanelAdminUser = Depends(require_admin),
    db: Session = Depends(get_db),
) -> PaginatedResponse:
    items, total = fetch_profile_sync_events(db, page, page_size, doc_key, has_conflict)
    return PaginatedResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/tasks/manual", response_model=PaginatedResponse)
def admin_manual_tasks(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    _: PanelAdminUser = Depends(require_admin),
) -> PaginatedResponse:
    tasks = list_manual_tasks()
    start = (page - 1) * page_size
    end = start + page_size
    return PaginatedResponse(items=tasks[start:end], total=len(tasks), page=page, page_size=page_size)


@router.post("/tasks/manual", status_code=status.HTTP_201_CREATED)
def admin_create_manual_task(
    payload: CreateManualTaskRequest,
    _: PanelAdminUser = Depends(require_admin),
) -> dict:
    return create_manual_task(payload.title, payload.prompt, payload.due_at)


@router.patch("/tasks/manual/{task_id}")
def admin_update_manual_task(
    task_id: str,
    payload: UpdateManualTaskRequest,
    _: PanelAdminUser = Depends(require_admin),
) -> dict:
    task = update_manual_task(task_id, payload.status)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.get("/tasks/scheduled", response_model=PaginatedResponse)
def admin_scheduled_tasks(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    _: PanelAdminUser = Depends(require_admin),
) -> PaginatedResponse:
    tasks = list_scheduled_tasks()
    start = (page - 1) * page_size
    end = start + page_size
    return PaginatedResponse(items=tasks[start:end], total=len(tasks), page=page, page_size=page_size)


@router.post("/tasks/scheduled", status_code=status.HTTP_201_CREATED)
def admin_create_scheduled_task(
    payload: CreateScheduledTaskRequest,
    _: PanelAdminUser = Depends(require_admin),
) -> dict:
    return create_scheduled_task(
        name=payload.name,
        message=payload.message,
        schedule_kind=payload.schedule_kind,
        tz=payload.tz,
        cron_expr=payload.cron_expr,
        every_minutes=payload.every_minutes,
        run_at=payload.run_at,
    )
