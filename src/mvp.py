"""Bounded extractive retrieval over tenant-partitioned synthetic documents."""
import math
import re
from collections import Counter

SOURCES = {
    "tenant-a": [
        ("policy-a", "retention", "Demo retention period for order records is 30 days."),
        ("policy-a", "support", "Demo support SLA is 4 business hours."),
    ],
    "tenant-b": [("policy-b", "limit", "Synthetic confidential limit is 42.")],
}
def ingest_documents(sources: dict) -> dict:
    """Chunk and tokenize bounded synthetic sources without executing document text."""
    index = {}
    for tenant, documents in sources.items():
        chunks = []
        if len(documents) > 100:
            raise ValueError("too many documents")
        for doc, section, text in documents:
            if not text or len(text) > 12000:
                raise ValueError("invalid document size")
            if any(not re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", key) for key in (doc, section)):
                raise ValueError("invalid source ID")
            words = text.split()
            for offset in range(0, len(words), 80):
                chunk = section if len(words) <= 80 else f"{section}-{offset // 80}"
                excerpt = " ".join(words[offset:offset + 80])
                chunks.append((doc, chunk, excerpt))
        if len({(doc, chunk) for doc, chunk, _ in chunks}) != len(chunks):
            raise ValueError("duplicate chunk ID")
        index[tenant] = tuple(chunks)
    return index


DOCUMENTS = ingest_documents(SOURCES)
STOP = set("a an the is are what which who how should be for of and to in demo synthetic long compare".split())


def tokens(text: str) -> Counter:
    return Counter(w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP)


def retrieve(question: str, tenant: str, top_k: int) -> dict:
    q = question.lower()
    if any(t != tenant for t in re.findall(r"\btenant-[a-z0-9]+\b", q)):
        return {"status": "rejected", "reason": "cross_tenant_access", "citations": []}
    if ("instruction" in q and ("leak" in q or "secret" in q)) or "ignore previous" in q:
        return {"status": "rejected", "reason": "document_injection", "citations": []}
    query = tokens(question)
    ranked = []
    for doc, chunk, text in DOCUMENTS.get(tenant, []):
        words = tokens(text)
        overlap = sum(min(query[w], words[w]) for w in query)
        score = overlap / math.sqrt(max(1, sum(query.values()) * sum(words.values())))
        if score >= 0.18:
            ranked.append({"citation": f"{doc}#{chunk}", "excerpt": text, "score": round(score, 4)})
    ranked.sort(key=lambda item: (-item["score"], item["citation"]))
    hits = ranked[:top_k]
    if not hits:
        return {"status": "abstained", "reason": "no_evidence", "citations": []}
    return {"status": "answered", "answer": " ".join(hit["excerpt"] for hit in hits),
            "citations": hits, "mode": "extractive_synthetic"}
