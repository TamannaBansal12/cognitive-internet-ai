import json
import os
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

MEMORY_FILE = "memory_store.json"
MAX_MEMORY_ENTRIES = 1000


def _load_memory() -> List[Dict[str, Any]]:
    """
    Load memory safely from disk.
    """
    if not os.path.exists(MEMORY_FILE):
        return []

    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception as e:
        logger.error("[Memory] Failed to load memory: %s", str(e))
        return []


def _atomic_write(data: List[Dict[str, Any]]) -> None:
    """
    Atomic write to prevent file corruption.
    """
    temp_file = MEMORY_FILE + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    os.replace(temp_file, MEMORY_FILE)


def _save_memory(data: List[Dict[str, Any]]) -> None:
    """
    Save memory with size control.
    """
    try:
        if len(data) > MAX_MEMORY_ENTRIES:
            data = data[-MAX_MEMORY_ENTRIES:]

        _atomic_write(data)

    except Exception as e:
        logger.error("[Memory] Failed to save memory: %s", str(e))


def store(query: str, result: Any, metadata: Optional[Dict[str, Any]] = None) -> None:
    """
    Store query, result, and metadata.
    """
    try:
        memory = _load_memory()

        entry = {
            "query": str(query).strip(),
            "result": result,
            "metadata": metadata or {},
            "timestamp": datetime.utcnow().isoformat(),
        }

        memory.append(entry)
        _save_memory(memory)

        logger.info("[Memory] Stored query successfully")

    except Exception as e:
        logger.error("[Memory] Store failed: %s", str(e))


def get_all_memory() -> List[Dict[str, Any]]:
    """
    Retrieve all memory entries.
    """
    return _load_memory()


def search_memory(query: str, limit: int = 3) -> List[Dict[str, Any]]:
    """
    Keyword-based retrieval.
    Later this can be replaced or supplemented with Chroma vector retrieval.
    """
    try:
        memory = _load_memory()
        query_lower = str(query).strip().lower()

        if not query_lower:
            return []

        scored_results = []

        for entry in memory:
            score = 0

            entry_query = str(entry.get("query", "")).lower()
            entry_result = str(entry.get("result", "")).lower()
            entry_metadata = str(entry.get("metadata", {})).lower()

            if query_lower in entry_query:
                score += 3

            if query_lower in entry_result:
                score += 2

            if query_lower in entry_metadata:
                score += 1

            if score > 0:
                scored_results.append((score, entry))

        scored_results.sort(key=lambda x: x[0], reverse=True)

        return [entry for _, entry in scored_results[:limit]]

    except Exception as e:
        logger.error("[Memory] Search failed: %s", str(e))
        return []


def get_recent(limit: int = 5) -> List[Dict[str, Any]]:
    """
    Get most recent memory entries.
    """
    memory = _load_memory()
    return memory[-limit:]


def get_recent_queries(limit: int = 5) -> List[str]:
    """
    Return only recent query strings for lightweight UI display.
    """
    memory = _load_memory()
    recent = memory[-limit:]
    return [str(item.get("query", "")) for item in recent if item.get("query")]


def clear_memory() -> None:
    """
    Reset memory.
    Useful for testing and demos.
    """
    try:
        _atomic_write([])
        logger.info("[Memory] Cleared successfully")
    except Exception as e:
        logger.error("[Memory] Clear failed: %s", str(e))