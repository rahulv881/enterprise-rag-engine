# High-level design: Enterprise RAG Engine

## Scope and flow

Authenticated request → tenant-filtered lexical/vector retrieval → reciprocal rank fusion → optional reranker → grounded answer + chunk citations.

## Components

- **API service:** independently deployable Python/FastAPI service, versioned HTTP contract, health endpoint, strict request validation.
- **Domain:** FastAPI, PostgreSQL full-text + pgvector, embedding adapter. OpenSearch is a later scale experiment; Hugging Face is deferred.
- **Data:** Tenant-scoped documents and chunks with immutable source references, embedding model and content hash. Vector dimensions chosen with embedding provider.
- **Model integration:** external provider behind an adapter; timeouts, token limit and retry budget; no real model calls in CI.
- **Security:** Treat documents as untrusted content, enforce tenant metadata at retrieval time, strip instructions in docs from control flow; return evidence or abstain. Avoid logging document text.
- **Operations:** bounded concurrency, request ID, structured logs without prompt bodies/credentials, OpenTelemetry instrumentation in integration milestone. Capture latency, errors, token usage and evaluation drift.
- **Hosting proposal:** Azure Container Apps Consumption, a shared dev environment and independently scoped runtime identities; internal ingress until API authentication is implemented. Neon Postgres per project. Separate CI identity (OIDC, main-only) from runtime identity. Key Vault secret references scoped to the relevant application. More powerful infrastructure (AKS/OpenSearch) only after workload evidence and budget approval.

## Non-goals
Production-grade SLA, real customer/patient data, paid load runs, autonomous remediation, fine-tuning, Hugging Face datasets. Spider integration is deferred for Analytics MVP.

## Success criteria
Deterministic contract tests green; no credentials in code/logs; all domain golden cases measured before calling the MVP complete. Build ingestion, chunking, retrieval, citations and repeatable quality evaluations on Day 3.

The current release only establishes foundational API, fixtures, tests and infrastructure templates. No real auth, model pipeline, or hosted application is claimed.
