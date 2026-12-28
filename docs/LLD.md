# Low-level design: Enterprise RAG Engine

## API contract

| Route | Method | Input / output |
|---|---|---|
| /healthz | GET | Liveness: status and service name only. |
| /v1/capabilities | GET | Stage and feature flags; never reports a dependency as connected. |
| /v1/rag/query | POST | question, request_id, bounded top_k; response: answer, citations [{document_id, chunk_id, quote}], score, abstained. Citation validity verified against authorized retrieved chunks. |

Validation: reject missing and unknown properties with HTTP 422. UUID request ID for correlation; use authenticated caller identity/tenant from verified token once implemented, not request text. Bound inputs. The domain route returns HTTP 501 until execution is implemented. Do not expose this foundation publicly as an enterprise-authenticated API.

Example request (synthetic):

```json
{
  "question": "How long should synthetic order records be retained?",
  "request_id": "00000000-0000-4000-8000-000000000001",
  "top_k": 3
}
```

## Modules / interfaces

- src/app.py: transport, request models and health, capability and domain contract.
- Future domain service/orchestrator: pure state transitions; typed state containing request id, authorized tenant, input, evidence/results, errors and budget; no raw credentials.
- Future adapters: model, database and/or telemetry; dependency injection for fakes, per-call timeouts and bounded retries.
- migrations/: SQL schema and seed; apply via direct connection using a separate owner/migration role, then use a least-privilege app role and pooled connections. Migration 001 is versioned, apply exactly once.
- evals/: versioned synthetic cases; neither generated outputs nor predictions count as ground truth.

Security and failure: Treat documents as untrusted content, enforce tenant metadata at retrieval time, strip instructions in docs from control flow; return evidence or abstain. Avoid logging document text.

## Tests / metrics

Current tests: liveness, input validation, feature flags, contract response, OpenAPI route, golden format. Day-specific tests: r01 citation; r02 citation; r03 reject; r04 reject; r05 abstain; r06 citation. Proposed gate: all safety rejections must pass, no tenant leakage, deterministic accuracy ≥ 90% on reviewed cases, p95 reported by workload (not a production SLA), cost and latency tracked once real calls exist.

## Data
Tenant-scoped documents and chunks with immutable source references, embedding model and content hash. Vector dimensions chosen with embedding provider. Do not apply schema or seed to any existing enterprise database. Fixture and migrations are unverified until run within an isolated development branch.

## Runtime flow
Authenticated request → tenant-filtered lexical/vector retrieval → reciprocal rank fusion → optional reranker → grounded answer + chunk citations.
