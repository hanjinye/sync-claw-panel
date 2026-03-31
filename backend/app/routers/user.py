from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import require_user
from ..models import PanelUser
from ..query_service import fetch_conversations, fetch_recent_rows, fetch_scalar
from ..schemas import DashboardCard, DashboardResponse, PaginatedResponse


router = APIRouter(prefix="/user", tags=["user"])


@router.get("/dashboard", response_model=DashboardResponse)
def user_dashboard(
    current_user: PanelUser = Depends(require_user),
    db: Session = Depends(get_db),
) -> DashboardResponse:
    account_id = current_user.account_id
    cards = [
        DashboardCard(
            label="我的消息数",
            value=fetch_scalar(
                db,
                "SELECT COUNT(*) FROM sync_claw_cloud.conversation_turns WHERE account_id = :account_id",
                {"account_id": account_id},
            ),
        ),
        DashboardCard(
            label="我的渠道数",
            value=fetch_scalar(
                db,
                """
                SELECT COUNT(DISTINCT COALESCE(channel_id, ''))
                FROM sync_claw_cloud.conversation_turns
                WHERE account_id = :account_id
                """,
                {"account_id": account_id},
            ),
        ),
    ]
    recent_conversations = fetch_recent_rows(
        db,
        """
        SELECT id, participant, account_id, channel_id, question, reply, created_at
        FROM sync_claw_cloud.conversation_turns
        WHERE account_id = :account_id
        ORDER BY created_at DESC, id DESC
        LIMIT 8
        """,
        {"account_id": account_id},
    )
    return DashboardResponse(cards=cards, recent_conversations=recent_conversations, recent_sync_events=[])


@router.get("/conversations", response_model=PaginatedResponse)
def user_conversations(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    channel_id: str | None = None,
    agent_id: str | None = None,
    session_key: str | None = None,
    current_user: PanelUser = Depends(require_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse:
    items, total = fetch_conversations(
        db,
        page,
        page_size,
        account_id=current_user.account_id,
        channel_id=channel_id,
        agent_id=agent_id,
        session_key=session_key,
    )
    return PaginatedResponse(items=items, total=total, page=page, page_size=page_size)
