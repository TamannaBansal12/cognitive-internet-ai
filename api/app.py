import os
import time
import logging
from datetime import datetime
from typing import Optional, Dict, Any, List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from main import run
from memory.memory import get_recent, get_all_memory
from retrieval.ingest import ingest_documents

# =====================================================
# LOGGING
# =====================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger(__name__)

# =====================================================
# CONFIG
# =====================================================

APP_NAME = "Agentic GenAI Financial Intelligence API"
APP_VERSION = "2.0.0"
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

# =====================================================
# FASTAPI APP
# =====================================================

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="Enterprise Multi-Agent AI backend powered by FastAPI + LangGraph + Ollama + Chroma",
)

# =====================================================
# CORS
# =====================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================================
# IN-MEMORY ANALYTICS
# =====================================================

APP_METRICS = {
    "total_runs": 0,
    "successful_runs": 0,
    "failed_runs": 0,
    "total_runtime_sec": 0.0,
    "last_run_at": None,
    "last_query": None,
}

# =====================================================
# REQUEST MODELS
# =====================================================

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=2, description="User intelligence query")


class IngestRequest(BaseModel):
    folder_path: Optional[str] = None
    reset: bool = True


# =====================================================
# HELPERS
# =====================================================

def _now():
    return datetime.utcnow().isoformat()


def _avg_runtime() -> float:
    if APP_METRICS["total_runs"] == 0:
        return 0.0
    return round(
        APP_METRICS["total_runtime_sec"] / APP_METRICS["total_runs"],
        2
    )


def _safe_len(value):
    try:
        return len(value)
    except:
        return 0


# =====================================================
# ROOT
# =====================================================

@app.get("/")
def root():
    return {
        "message": APP_NAME,
        "version": APP_VERSION,
        "status": "online",
        "environment": ENVIRONMENT,
        "docs": "/docs",
    }


# =====================================================
# HEALTH CHECK
# =====================================================

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "timestamp": _now(),
        "backend": "FastAPI",
        "pipeline": "LangGraph",
        "frontend": "Streamlit",
        "llm": "Ollama",
        "vector_db": "Chroma",
        "environment": ENVIRONMENT,
        "uptime_ready": True,
    }


# =====================================================
# RUN PIPELINE
# =====================================================

@app.post("/run")
def run_pipeline(request: QueryRequest):
    query = request.query.strip()

    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    start = time.time()

    try:
        logger.info("[RUN] Query received: %s", query)

        result = run(query)

        runtime = round(time.time() - start, 2)

        # analytics update
        APP_METRICS["total_runs"] += 1
        APP_METRICS["successful_runs"] += 1
        APP_METRICS["total_runtime_sec"] += runtime
        APP_METRICS["last_run_at"] = _now()
        APP_METRICS["last_query"] = query

        return {
            "status": "success",
            "runtime_sec": runtime,
            "timestamp": _now(),
            "data": result,
            "analytics": {
                "total_runs": APP_METRICS["total_runs"],
                "avg_runtime_sec": _avg_runtime(),
            },
        }

    except Exception as e:
        runtime = round(time.time() - start, 2)

        APP_METRICS["total_runs"] += 1
        APP_METRICS["failed_runs"] += 1
        APP_METRICS["total_runtime_sec"] += runtime
        APP_METRICS["last_run_at"] = _now()
        APP_METRICS["last_query"] = query

        logger.exception("[RUN ERROR] %s", str(e))

        return {
            "status": "failed",
            "runtime_sec": runtime,
            "timestamp": _now(),
            "error": str(e),
        }


# =====================================================
# MEMORY RECENT
# =====================================================

@app.get("/memory")
def memory(limit: int = 5):
    try:
        data = get_recent(limit)

        return {
            "status": "success",
            "count": _safe_len(data),
            "memory": data,
        }

    except Exception as e:
        logger.exception("[MEMORY ERROR]")
        return {
            "status": "failed",
            "error": str(e),
        }


# =====================================================
# MEMORY ALL
# =====================================================

@app.get("/memory/all")
def memory_all():
    try:
        data = get_all_memory()

        return {
            "status": "success",
            "count": _safe_len(data),
            "memory": data,
        }

    except Exception as e:
        logger.exception("[MEMORY ALL ERROR]")
        return {
            "status": "failed",
            "error": str(e),
        }


# =====================================================
# INGEST DOCS
# =====================================================

@app.post("/ingest")
def ingest(request: IngestRequest):
    try:
        logger.info("[INGEST] Starting ingestion")

        result = ingest_documents(
            folder_path=request.folder_path if request.folder_path else None,
            reset=request.reset,
        )

        return {
            "status": "success",
            "timestamp": _now(),
            "result": result,
        }

    except Exception as e:
        logger.exception("[INGEST ERROR]")
        return {
            "status": "failed",
            "error": str(e),
        }


# =====================================================
# ANALYTICS
# =====================================================

@app.get("/analytics")
def analytics():
    return {
        "status": "success",
        "metrics": {
            "total_runs": APP_METRICS["total_runs"],
            "successful_runs": APP_METRICS["successful_runs"],
            "failed_runs": APP_METRICS["failed_runs"],
            "avg_runtime_sec": _avg_runtime(),
            "last_run_at": APP_METRICS["last_run_at"],
            "last_query": APP_METRICS["last_query"],
        },
    }


# =====================================================
# SYSTEM INFO
# =====================================================

@app.get("/system")
def system():
    return {
        "status": "success",
        "project": "Enterprise Agentic GenAI Intelligence Platform",
        "backend": "FastAPI",
        "frontend": "Streamlit",
        "pipeline": "LangGraph",
        "llm_runtime": "Ollama",
        "vector_db": "Chroma",
        "memory": "JSON + Retrieval",
        "agents": [
            "research_agent",
            "analytical_agent",
            "prediction_agent",
            "critic_agent",
        ],
        "deployment_ready": True,
        "version": APP_VERSION,
    }


# =====================================================
# READY CHECK
# =====================================================

@app.get("/ready")
def ready():
    return {
        "status": "ready",
        "message": "System is ready for inference requests."
    }