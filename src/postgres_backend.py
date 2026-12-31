"""Optional tenant-scoped Postgres lexical retrieval using prepared query parameters."""
import os

import psycopg


def retrieve_postgres(question: str, tenant: str, top_k: int) -> dict:
    dsn = os.getenv("DATABASE_URL")
    if not dsn:
        return {"status": "failed", "reason": "database_configuration_missing", "citations": []}
    try:
        with psycopg.connect(dsn, connect_timeout=5, prepare_threshold=None) as conn:
            with conn.cursor() as cursor:
                cursor.execute("SET TRANSACTION READ ONLY")
                cursor.execute("SET LOCAL statement_timeout = '2000ms'")
                cursor.execute("SET LOCAL lock_timeout = '500ms'")
                cursor.execute("""
                    SELECT r.rolsuper OR r.rolbypassrls OR pg_has_role(c.relowner, 'MEMBER'),
                           c.relrowsecurity AND c.relforcerowsecurity
                    FROM pg_roles r, pg_class c
                    WHERE r.rolname = current_user AND c.oid = 'rag.chunks'::regclass
                """)
                role = cursor.fetchone()
                if role is None or role[0] or not role[1]:
                    return {"status": "failed", "reason": "unsafe_database_role", "citations": []}
                cursor.execute("SELECT set_config('app.tenant_id', %s, true)", (tenant,))
                # Restrict before ranking; use OR across bounded content terms.
                from src.mvp import tokens
                words = list(tokens(question))[:24]
                if not words:
                    return {"status": "abstained", "reason": "no_evidence", "citations": []}
                query = " | ".join(words)
                cursor.execute("""
                    WITH q AS (SELECT to_tsquery('english', %s) AS query)
                    SELECT document_id, chunk_id, body, ts_rank_cd(search_vector, q.query)
                    FROM rag.chunks, q
                    WHERE tenant_id = %s AND search_vector @@ q.query
                    ORDER BY 4 DESC, document_id, chunk_id LIMIT %s
                """, (query, tenant, top_k))
                hits = [{"citation": f"{doc}#{chunk}", "excerpt": body, "score": round(float(score), 4)}
                        for doc, chunk, body, score in cursor.fetchall()]
    except (psycopg.Error, ValueError, TypeError):
        return {"status": "failed", "reason": "database_error", "citations": []}
    if not hits:
        return {"status": "abstained", "reason": "no_evidence", "citations": []}
    return {"status": "answered", "answer": " ".join(hit["excerpt"] for hit in hits),
            "citations": hits, "mode": "extractive_postgres"}
