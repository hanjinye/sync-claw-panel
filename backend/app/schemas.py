from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: Literal["admin", "user"]


class LoginRequest(BaseModel):
    username: str
    password: str
    login_type: Literal["admin", "user"]


class UserSummary(BaseModel):
    id: int
    username: str
    display_name: str
    is_active: bool
    role: Literal["admin", "user"]
    account_id: str | None = None

    model_config = ConfigDict(from_attributes=True)


class CreatePanelUserRequest(BaseModel):
    username: str
    password: str
    display_name: str
    account_id: str


class UpdatePanelUserRequest(BaseModel):
    display_name: str | None = None
    password: str | None = None
    account_id: str | None = None
    is_active: bool | None = None


class CreateAdminRequest(BaseModel):
    username: str
    password: str
    display_name: str


class UpdateAdminRequest(BaseModel):
    display_name: str | None = None
    password: str | None = None
    is_active: bool | None = None


class DashboardCard(BaseModel):
    label: str
    value: int


class DashboardResponse(BaseModel):
    cards: list[DashboardCard]
    recent_conversations: list[dict[str, Any]]
    recent_sync_events: list[dict[str, Any]]


class PaginatedResponse(BaseModel):
    items: list[dict[str, Any]]
    total: int
    page: int
    page_size: int


class CreateManualTaskRequest(BaseModel):
    title: str
    prompt: str
    due_at: str | None = None


class UpdateManualTaskRequest(BaseModel):
    status: str


class CreateScheduledTaskRequest(BaseModel):
    name: str
    message: str
    schedule_kind: Literal["cron", "every", "at"]
    cron_expr: str | None = None
    every_minutes: int | None = None
    run_at: str | None = None
    tz: str | None = None


class ProfileDocumentResponse(BaseModel):
    id: int
    doc_key: str
    logical_name: str
    source_path: str
    terminal: str | None
    client: str | None
    source_mtime: int | None
    metadata: dict[str, Any]
    created_at: datetime
    content: str


class ConversationResponse(BaseModel):
    id: int
    participant: str
    question: str
    reply: str
    terminal: str | None
    client: str | None
    session_key: str | None
    channel_id: str | None
    conversation_id: str | None
    account_id: str | None
    agent_id: str | None
    user_timestamp: int | None
    assistant_timestamp: int | None
    metadata: dict[str, Any]
    created_at: datetime
