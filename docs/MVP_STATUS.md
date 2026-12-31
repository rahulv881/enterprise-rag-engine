# Synthetic MVP checkpoint — 31 December 2026

Bounded synthetic document ingestion/chunking, tenant-partitioned lexical retrieval, ranked excerpts and citations. No arbitrary document instructions are executed.

## Not yet implemented or verified

No embeddings, pgvector, durable upload API, identity integration or generative answer model yet.

## Deployment gate

The existing OIDC federation is main-only; PR workflows remain keyless. Cloud deployment requires an owner-reviewed main promotion and confirmation of an existing app target or approval for new paid resources. Do not broaden federation, provision resources or deploy unreviewed PR code. Existing Bicep is staged, not proof of a live app.
