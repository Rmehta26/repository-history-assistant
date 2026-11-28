"""/api/kb — knowledge-base status, manual re-index, commit timeline; /api/metrics — latency."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from fastapi import APIRouter, BackgroundTasks, Depends, Query

from backend.auth import current_user
from backend.config import Settings, get_settings
from backend.jobs import run_job
from database.db import get_db
from rag.cache import get_cache
from rag.timing import summarize

router = APIRouter(prefix="/api", tags=["knowledge base"])


@router.get("/kb/status")
def kb_status(settings: Settings = Depends(get_settings), _user: str | None = Depends(current_user)):
    db = get_db()
    state = db.get_repo_state(settings.repository_full_name)
    return {
        "repository": settings.repository_full_name,
        "branch": settings.github_branch,
        "state": state,
        "cache_backend": get_cache().backend_name,
        "jobs": db.list_jobs(15),
    }


@router.post("/kb/reindex", status_code=202)
def kb_reindex(
    background: BackgroundTasks,
    mode: str = Query("incremental", pattern="^(incremental|full)$"),
    _user: str | None = Depends(current_user),
):
    job_id = get_db().create_job(mode, "manual")
    background.add_task(run_job, job_id, mode)
    return {"status": "queued", "job_id": job_id, "kind": mode}


@router.get("/commits")
def commits(
    limit: int = Query(30, ge=1, le=200),
    file_path: str | None = None,
    _user: str | None = Depends(current_user),
):
    """Commit timeline of the indexed repository, from the knowledge base."""
    from rag.store import get_collection

    where: dict[str, Any] = {"source_type": "commit"}
    if file_path:
        where = {"$and": [{"source_type": "commit"}, {"file_path": file_path}]}
    records = get_collection().get(where=where, include=["metadatas"])
    by_sha: dict[str, dict[str, Any]] = {}
    for meta in records.get("metadatas") or []:
        sha = meta.get("commit_sha")
        if not sha:
            continue
        entry = by_sha.setdefault(
            sha,
            {
                "sha": sha,
                "short_sha": sha[:8],
                "author": meta.get("author"),
                "date": meta.get("date"),
                "message": meta.get("message"),
                "files": set(),
            },
        )
        if meta.get("file_path"):
            entry["files"].add(meta["file_path"])
    ordered = sorted(by_sha.values(), key=lambda c: c.get("date") or "", reverse=True)[:limit]
    for entry in ordered:
        entry["files"] = sorted(entry["files"])
    return {"repository": get_settings().repository_full_name, "commits": ordered}


STAGES = (
    "total_ms", "ttft_ms", "classify_ms", "retrieve_code_ms", "retrieve_history_ms",
    "retrieve_pr_issue_ms", "rank_ms", "generate_ms", "cache_lookup_ms",
)


@router.get("/metrics/latency")
def latency(limit: int = Query(500, ge=1, le=5000), _user: str | None = Depends(current_user)):
    rows = get_db().recent_timings(limit)
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups["all"].append(row)
        groups["cached" if row["cache_hit"] else "uncached"].append(row)
        groups[f"model:{row['model']}"].append(row)
    summary = {
        name: {
            stage: summarize([float(r["timings"][stage]) for r in items if stage in r["timings"]])
            for stage in STAGES
        }
        for name, items in groups.items()
    }
    return {"samples": len(rows), "groups": summary, "recent": rows[:50]}
