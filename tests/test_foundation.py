"""Tests of the foundation HTTP contract and versioned golden-case format."""
import json
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from src.app import SERVICE, app

CLIENT = TestClient(app)
ROOT = Path(__file__).resolve().parents[1]
SAMPLE = {
    "question": "How long should synthetic order records be retained?",
    "request_id": "00000000-0000-4000-8000-000000000001",
    "top_k": 3
}


class FoundationTests(unittest.TestCase):
    def test_health(self):
        response = CLIENT.get("/healthz")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "service": SERVICE})

    def test_capabilities_truthful(self):
        body = CLIENT.get("/v1/capabilities").json()
        self.assertEqual(body["stage"], "synthetic_mvp")
        self.assertFalse(body["external_dependencies_enabled"])
        self.assertEqual(body["domain_execution_enabled"], True)

    def test_contract_validates_input(self):
        self.assertEqual(CLIENT.post("/v1/rag/query", json={}).status_code, 422)
        self.assertEqual(CLIENT.post("/v1/rag/query", json={**SAMPLE, "unknown": "discard"}).status_code, 422)

    def test_domain_contract(self):
        response = CLIENT.post("/v1/rag/query", json=SAMPLE)
        self.assertEqual(response.status_code, 200)
        self.assertIn(response.json()["status"], ("answered", "hypothesis"))

    def test_openapi_route(self):
        self.assertIn("/v1/rag/query", CLIENT.get("/openapi.json").json()["paths"])

    def test_golden_dataset_structure(self):
        data = json.loads((ROOT / "evals/golden_dataset.json").read_text())
        self.assertEqual(data["version"], "1.0")
        self.assertEqual(data["source"], "synthetic")
        cases = data["cases"]
        self.assertGreaterEqual(len(cases), 6)
        self.assertEqual(len({c["id"] for c in cases}), len(cases))
        for case in cases:
            self.assertTrue(all(case.get(key) for key in ("id", "input", "metric", "expected")))
