import os
import unittest
from unittest.mock import patch

import psycopg

from src.postgres_backend import retrieve_postgres


@unittest.skipUnless(os.getenv("PORTFOLIO_TEST_DATABASE_URL"), "requires disposable Postgres")
class PostgresIntegrationTests(unittest.TestCase):
    def test_retrieval_and_isolation(self):
        dsn = os.environ["PORTFOLIO_TEST_DATABASE_URL"]
        with patch.dict(os.environ, {"DATABASE_URL": dsn}):
            self.assertIn("30 days", retrieve_postgres("retention period", "tenant-a", 5)["answer"])
            self.assertEqual(retrieve_postgres("confidential limit", "tenant-a", 5)["status"], "abstained")
            self.assertIn("42", retrieve_postgres("confidential limit", "tenant-b", 5)["answer"])
        with psycopg.connect(dsn) as conn:
            conn.execute("SELECT set_config('app.tenant_id','tenant-a',true)")
            self.assertEqual(conn.execute("SELECT DISTINCT tenant_id FROM rag.chunks").fetchall(), [("tenant-a",)])
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                conn.execute("DELETE FROM rag.chunks")

    def test_owner_rejected(self):
        with patch.dict(os.environ, {"DATABASE_URL": os.environ["PORTFOLIO_TEST_ADMIN_URL"]}):
            self.assertEqual(retrieve_postgres("retention", "tenant-a", 5)["reason"], "unsafe_database_role")
