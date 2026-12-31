"""Synthetic MVP: no external service or secret access on import."""
import os
from uuid import UUID

from fastapi import FastAPI

from src.mvp import retrieve
from pydantic import BaseModel, ConfigDict, Field

SERVICE = "enterprise-rag-engine"
app = FastAPI(title="Enterprise RAG Engine", version="0.2.0", description="Portfolio MVP; synthetic data only.")


class RetrievalQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=2000)
    request_id: UUID
    top_k: int = Field(default=5, ge=1, le=20)


@app.get("/healthz")
def health() -> dict[str, str]:
    return {"status": "ok", "service": SERVICE}


@app.get("/v1/capabilities")
def capabilities() -> dict[str, str | bool]:
    return {
        "service": SERVICE,
        "stage": "synthetic_mvp",
        "external_dependencies_enabled": os.getenv("RAG_BACKEND", "fixture") == "postgres",
        "domain_execution_enabled": True,
    }


@app.post("/v1/rag/query")
def query(request: RetrievalQuery) -> dict:
    # Always apply the same pre-retrieval injection and tenant checks.
    result = retrieve(request.question, "tenant-a", request.top_k)
    if result["status"] == "rejected":
        return result
    if os.getenv("RAG_BACKEND", "fixture") == "postgres":
        from src.postgres_backend import retrieve_postgres
        return retrieve_postgres(request.question, "tenant-a", request.top_k)
    return result
