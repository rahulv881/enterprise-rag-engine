"""Day 1 foundation: no external service or secret access on import."""
from uuid import UUID

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

SERVICE = "enterprise-rag-engine"
app = FastAPI(title="Enterprise RAG Engine", version="0.1.0", description="Portfolio foundation; synthetic data only.")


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
        "stage": "foundation",
        "external_dependencies_enabled": False,
        "domain_execution_enabled": False,
    }


@app.post("/v1/rag/query", status_code=501)
def planned_endpoint(request: RetrievalQuery) -> None:
    # The contract is testable; no agent or data access is enabled yet.
    raise HTTPException(status_code=501, detail="Agent execution is not implemented in the foundation release.")
