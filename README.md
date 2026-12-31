# Enterprise RAG Engine

Authenticated request → tenant-filtered lexical/vector retrieval → reciprocal rank fusion → optional reranker → grounded answer + chunk citations.

**Status:** Synthetic MVP baseline (not production-ready). Bounded synthetic document ingestion/chunking, tenant-partitioned lexical retrieval, ranked excerpts and citations. No arbitrary document instructions are executed.

- HLD: [docs/HLD.md](docs/HLD.md)
- LLD and API contracts: [docs/LLD.md](docs/LLD.md)
- System diagram: [docs/architecture.md](docs/architecture.md)
- Deployment: [infra/README.md](infra/README.md)
- Evaluation plan: [evals/README.md](evals/README.md)
- Synthetic schema and seed: [migrations](migrations/)

## Cloud development loop

Feature branch → pull request → GitHub Actions lint/test/container/infra build → review → merge → manually approved dev deployment → smoke/evaluation tests. Cloud CI runs without Azure or OpenAI credentials; the existing manual OIDC smoke test runs only on main.

## Reproduce locally (optional, not required for cloud CI)

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
docker compose up --build
curl http://127.0.0.1:8000/healthz
```

Swagger: /docs. The synthetic contracts are visible in /openapi.json. No public deployed endpoint yet. All sample material is fictional. License selection is pending owner approval.

## Verified scope and limitations

Optional Postgres full-text retrieval uses restricted role and tenant-local RLS. No embeddings, pgvector, durable upload API, identity integration or generative answer model yet. Azure Bicep remains staged; no paid resources or live hosted endpoint claimed.

Execute the versioned 12-case synthetic regression suite with `python -m unittest discover -s tests -v`. For loopback API load smoke, start Uvicorn in demo mode then run `python -m benchmarks.domain_load --requests 40 --concurrency 4`. Results exclude live model and database latency.
