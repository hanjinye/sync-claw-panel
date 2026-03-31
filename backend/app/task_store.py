import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from .config import get_settings


settings = get_settings()
OPENCLAW_HOME = Path(settings.openclaw_home).expanduser()
MANUAL_TASKS_PATH = OPENCLAW_HOME / "tasks" / "tasks.json"
CRON_JOBS_PATH = OPENCLAW_HOME / "cron" / "jobs.json"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path, default: dict[str, Any]) -> dict[str, Any]:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return default


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def list_manual_tasks() -> list[dict[str, Any]]:
    payload = _read_json(MANUAL_TASKS_PATH, {"version": 1, "tasks": []})
    tasks = payload.get("tasks", [])
    if not isinstance(tasks, list):
        return []
    return sorted(tasks, key=lambda item: item.get("updated_at", ""), reverse=True)


def create_manual_task(title: str, prompt: str, due_at: str | None = None) -> dict[str, Any]:
    payload = _read_json(MANUAL_TASKS_PATH, {"version": 1, "tasks": []})
    task = {
        "id": f"task-{uuid4()}",
        "title": title,
        "prompt": prompt,
        "kind": "manual",
        "status": "pending",
        "due_at": due_at,
        "created_at": _now_iso(),
        "updated_at": _now_iso(),
    }
    payload.setdefault("tasks", []).insert(0, task)
    _write_json(MANUAL_TASKS_PATH, payload)
    return task


def update_manual_task(task_id: str, status: str | None = None) -> dict[str, Any] | None:
    payload = _read_json(MANUAL_TASKS_PATH, {"version": 1, "tasks": []})
    tasks = payload.get("tasks", [])
    if not isinstance(tasks, list):
        return None
    for task in tasks:
        if task.get("id") != task_id:
            continue
        if status:
            task["status"] = status
        task["updated_at"] = _now_iso()
        _write_json(MANUAL_TASKS_PATH, payload)
        return task
    return None


def list_scheduled_tasks() -> list[dict[str, Any]]:
    payload = _read_json(CRON_JOBS_PATH, {"version": 1, "jobs": []})
    jobs = payload.get("jobs", [])
    if not isinstance(jobs, list):
        return []
    return sorted(jobs, key=lambda item: item.get("updatedAtMs", 0), reverse=True)


def create_scheduled_task(
    name: str,
    message: str,
    schedule_kind: str,
    tz: str | None = None,
    cron_expr: str | None = None,
    every_minutes: int | None = None,
    run_at: str | None = None,
) -> dict[str, Any]:
    payload = _read_json(CRON_JOBS_PATH, {"version": 1, "jobs": []})
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)

    schedule: dict[str, Any]
    if schedule_kind == "cron":
        schedule = {"kind": "cron", "expr": cron_expr, "tz": tz or "Asia/Shanghai"}
    elif schedule_kind == "every":
        schedule = {"kind": "every", "everyMs": int((every_minutes or 1) * 60_000)}
    else:
        schedule = {"kind": "at", "at": run_at}

    job = {
        "id": f"cron-{uuid4()}",
        "name": name,
        "enabled": True,
        "schedule": schedule,
        "sessionTarget": "isolated",
        "wakeMode": "now",
        "payload": {
            "kind": "agentTurn",
            "message": message,
        },
        "createdAtMs": now_ms,
        "updatedAtMs": now_ms,
    }
    payload.setdefault("jobs", []).insert(0, job)
    _write_json(CRON_JOBS_PATH, payload)
    return job
