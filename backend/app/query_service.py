from collections.abc import Sequence
from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session


def paginate(page: int, page_size: int) -> tuple[int, int]:
    safe_page = max(page, 1)
    safe_size = max(1, min(page_size, 100))
    return safe_page, safe_size


def _fetch_items(
    db: Session,
    sql: str,
    count_sql: str,
    params: dict[str, Any],
) -> tuple[list[dict[str, Any]], int]:
    items = [dict(row) for row in db.execute(text(sql), params).mappings().all()]
    total = int(db.execute(text(count_sql), params).scalar_one())
    return items, total


def fetch_conversations(
    db: Session,
    page: int,
    page_size: int,
    account_id: str | None = None,
    channel_id: str | None = None,
    agent_id: str | None = None,
    session_key: str | None = None,
) -> tuple[list[dict[str, Any]], int]:
    page, page_size = paginate(page, page_size)
    filters: list[str] = ["1=1"]
    params: dict[str, Any] = {"limit": page_size, "offset": (page - 1) * page_size}

    if account_id:
        filters.append("account_id = :account_id")
        params["account_id"] = account_id
    if channel_id:
        filters.append("channel_id = :channel_id")
        params["channel_id"] = channel_id
    if agent_id:
        filters.append("agent_id = :agent_id")
        params["agent_id"] = agent_id
    if session_key:
        filters.append("session_key = :session_key")
        params["session_key"] = session_key

    where_clause = " AND ".join(filters)
    sql = f"""
        SELECT id, participant, question, reply, terminal, client, session_key, channel_id,
               conversation_id, account_id, agent_id, user_timestamp, assistant_timestamp,
               metadata, created_at
        FROM sync_claw_cloud.conversation_turns
        WHERE {where_clause}
        ORDER BY created_at DESC, id DESC
        LIMIT :limit OFFSET :offset
    """
    count_sql = f"""
        SELECT COUNT(*) FROM sync_claw_cloud.conversation_turns
        WHERE {where_clause}
    """
    return _fetch_items(db, sql, count_sql, params)


def fetch_memories(
    db: Session,
    page: int,
    page_size: int,
    category: str | None = None,
    scope: str | None = None,
    terminal: str | None = None,
) -> tuple[list[dict[str, Any]], int]:
    page, page_size = paginate(page, page_size)
    filters: list[str] = ["1=1"]
    params: dict[str, Any] = {"limit": page_size, "offset": (page - 1) * page_size}

    if category:
        filters.append("category = :category")
        params["category"] = category
    if scope:
        filters.append("scope = :scope")
        params["scope"] = scope
    if terminal:
        filters.append("terminal = :terminal")
        params["terminal"] = terminal

    where_clause = " AND ".join(filters)
    sql = f"""
        SELECT id, text, category, scope, importance, timestamp, metadata, terminal, client,
               session_key, created_at
        FROM sync_claw_cloud.memories
        WHERE {where_clause}
        ORDER BY created_at DESC
        LIMIT :limit OFFSET :offset
    """
    count_sql = f"SELECT COUNT(*) FROM sync_claw_cloud.memories WHERE {where_clause}"
    return _fetch_items(db, sql, count_sql, params)


def fetch_profile_documents(
    db: Session,
    page: int,
    page_size: int,
    doc_key: str | None = None,
) -> tuple[list[dict[str, Any]], int]:
    page, page_size = paginate(page, page_size)
    filters = ["1=1"]
    params: dict[str, Any] = {"limit": page_size, "offset": (page - 1) * page_size}
    if doc_key:
        filters.append("doc_key = :doc_key")
        params["doc_key"] = doc_key

    where_clause = " AND ".join(filters)
    sql = f"""
        SELECT id, doc_key, logical_name, source_path, content, content_hash, terminal, client,
               source_mtime, metadata, created_at
        FROM sync_claw_cloud.profile_documents
        WHERE {where_clause}
        ORDER BY created_at DESC, id DESC
        LIMIT :limit OFFSET :offset
    """
    count_sql = f"SELECT COUNT(*) FROM sync_claw_cloud.profile_documents WHERE {where_clause}"
    return _fetch_items(db, sql, count_sql, params)


def fetch_profile_sync_events(
    db: Session,
    page: int,
    page_size: int,
    doc_key: str | None = None,
    has_conflict: bool | None = None,
) -> tuple[list[dict[str, Any]], int]:
    page, page_size = paginate(page, page_size)
    filters = ["1=1"]
    params: dict[str, Any] = {"limit": page_size, "offset": (page - 1) * page_size}
    if doc_key:
        filters.append("doc_key = :doc_key")
        params["doc_key"] = doc_key
    if has_conflict is not None:
        filters.append("has_conflict = :has_conflict")
        params["has_conflict"] = has_conflict

    where_clause = " AND ".join(filters)
    sql = f"""
        SELECT id, doc_key, logical_name, terminal, client, source, merge_strategy, local_action,
               pushed, has_conflict, remote_variant_count, merged_from_terminals, backup_path,
               target_path, content_hash, summary, metadata, created_at
        FROM sync_claw_cloud.profile_sync_events
        WHERE {where_clause}
        ORDER BY created_at DESC, id DESC
        LIMIT :limit OFFSET :offset
    """
    count_sql = f"SELECT COUNT(*) FROM sync_claw_cloud.profile_sync_events WHERE {where_clause}"
    return _fetch_items(db, sql, count_sql, params)


def fetch_recent_rows(db: Session, sql: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    return [dict(row) for row in db.execute(text(sql), params or {}).mappings().all()]


def fetch_scalar(db: Session, sql: str, params: dict[str, Any] | None = None) -> int:
    return int(db.execute(text(sql), params or {}).scalar_one())
