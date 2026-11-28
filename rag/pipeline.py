"""High-level question answering used by the API: cache → LangGraph → log timings.

`astream_answer` yields Server-Sent-Event payloads:
  {"type": "status",   "stage": ..., "intent": ...}
  {"type": "evidence", "evidence": [...]}
  {"type": "token",    "text": "..."}
  {"type": "done",     "answer": ..., "evidence": [...], "timings": {...}, ...}
"""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from typing import Any

from backend.config import get_settings
from database.db import get_db
from rag.cache import get_cache, make_key
from rag.graph import classify_question, get_graph
from rag.hybrid_v2 import get_searcher
from rag.llm import langfuse_callbacks, model_name
from rag.timing import StageTimer

logger = logging.getLogger(__name__)


def _index_version() -> str:
    settings = get_settings()
    state = get_db().get_repo_state(settings.repository_full_name)
    return (state or {}).get("last_indexed_sha") or "unindexed"


def _cache_key(question: str, history: str) -> str:
    return make_key(
        "answer",
        question.strip().lower(),
        history.strip().lower(),
        _index_version(),
        model_name(),
    )


def _finish(
    question: str,
    result: dict[str, Any],
    timer: StageTimer,
    cache_hit: bool,
) -> dict[str, Any]:
    timings = {**result.get("timings", {}), **timer.finish()}
    citations = result.get("citations") or {}
    payload = {
        "question": question,
        "answer": result.get("answer", ""),
        "intent": result.get("intent"),
        "evidence": result.get("evidence", []),
        "citations": citations,
        "confidence": "low" if citations and not citations.get("valid") else "normal",
        "prompt_version": result.get("prompt_version"),
        # the model that answered (set by generate, kept in cached answers); configured model otherwise
        "model": result.get("model") or model_name(),
        "cache_hit": cache_hit,
        "timings": timings,
    }
    try:
        payload["query_id"] = get_db().log_query(
            question,
            payload["intent"],
            payload["model"],
            payload["prompt_version"],
            cache_hit,
            len(payload["evidence"]),
            citations.get("valid") if citations else None,
            timings,
        )
    except Exception as error:  # logging must never break answering
        logger.warning("Could not log query: %s", error)
    return payload


async def answer_question(question: str, history: str = "", use_cache: bool = True) -> dict[str, Any]:
    timer = StageTimer()
    question = question.strip()
    cache = get_cache()
    key = _cache_key(question, history)
    if use_cache:
        with timer.stage("cache_lookup_ms"):
            cached = cache.get_json(key)
        if cached:
            return _finish(question, cached, timer, cache_hit=True)

    result = await get_graph().ainvoke(
        {"question": question, "history": history}, config={"callbacks": langfuse_callbacks()}
    )
    result = dict(result)
    result.pop("retrieved", None)
    result["timings"] = {
        **result.get("timings", {}),
        "embedding_cache_hit": float(get_searcher().last_embedding_cache_hit),
    }
    if result.get("evidence") and result.get("prompt_version") != "none":
        cache.set_json(key, result)
    return _finish(question, result, timer, cache_hit=False)


async def astream_answer(
    question: str, history: str = "", use_cache: bool = True
) -> AsyncIterator[dict[str, Any]]:
    timer = StageTimer()
    question = question.strip()
    cache = get_cache()
    key = _cache_key(question, history)

    if use_cache:
        with timer.stage("cache_lookup_ms"):
            cached = cache.get_json(key)
        if cached:
            timer.mark("ttft_ms")
            yield {"type": "status", "stage": "cache_hit", "intent": cached.get("intent")}
            yield {"type": "evidence", "evidence": cached.get("evidence", [])}
            yield {"type": "token", "text": cached.get("answer", "")}
            yield {"type": "done", **_finish(question, cached, timer, cache_hit=True)}
            return

    yield {"type": "status", "stage": "retrieving", "intent": classify_question(question)}
    final: dict[str, Any] = {}
    async for mode, chunk in get_graph().astream(
        {"question": question, "history": history},
        config={"callbacks": langfuse_callbacks()},
        stream_mode=["updates", "messages"],
    ):
        if mode == "messages":
            message, meta = chunk
            if meta.get("langgraph_node") == "generate":
                text = getattr(message, "content", "") or ""
                if text:
                    timer.mark("ttft_ms")
                    yield {"type": "token", "text": text}
            continue
        for node, update in chunk.items():
            if not update:
                continue
            for field, value in update.items():
                if field in ("retrieved", "timings"):
                    final.setdefault(field, [] if field == "retrieved" else {})
                    if field == "retrieved":
                        final[field].extend(value)
                    else:
                        final[field].update(value)
                else:
                    final[field] = value
            if node == "rank":
                yield {"type": "evidence", "evidence": update.get("evidence", [])}
                yield {"type": "status", "stage": "generating"}
            if node == "no_evidence":
                timer.mark("ttft_ms")
                yield {"type": "token", "text": update.get("answer", "")}

    final.pop("retrieved", None)
    final["timings"] = {
        **final.get("timings", {}),
        "embedding_cache_hit": float(get_searcher().last_embedding_cache_hit),
    }
    if final.get("evidence") and final.get("prompt_version") != "none":
        cache.set_json(key, final)
    yield {"type": "done", **_finish(question, final, timer, cache_hit=False)}
