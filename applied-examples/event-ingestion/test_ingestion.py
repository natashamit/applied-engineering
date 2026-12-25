import sqlite3
import unittest

from ingestion import ingest, initialize

EVENT = {
    "event_id": "evt_demo_001",
    "customer_id": "synthetic_customer_001",
    "event_type": "purchase",
    "occurred_at": "2026-01-15T12:00:00Z",
}


class IngestionTests(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        initialize(self.connection)

    def tearDown(self):
        self.connection.close()

    def count(self):
        return self.connection.execute("SELECT COUNT(*) FROM events").fetchone()[0]

    def test_insert(self):
        self.assertEqual(ingest(self.connection, EVENT), "stored")
        self.assertEqual(self.count(), 1)

    def test_duplicate(self):
        ingest(self.connection, EVENT)
        self.assertEqual(ingest(self.connection, dict(reversed(list(EVENT.items())))), "duplicate")
        self.assertEqual(self.count(), 1)

    def test_conflicting_identifier(self):
        ingest(self.connection, EVENT)
        with self.assertRaises(ValueError):
            ingest(self.connection, {**EVENT, "customer_id": "different_customer"})
        self.assertEqual(self.count(), 1)

    def test_invalid_input(self):
        for changes in (
            {"occurred_at": "yesterday"},
            {"occurred_at": "2026-01-15T12:00:00"},
            {"event_type": "unknown"},
            {"customer_id": ""},
            {"unexpected": "field"},
        ):
            with self.subTest(changes=changes):
                with self.assertRaises(ValueError):
                    ingest(self.connection, {**EVENT, **changes})
        self.assertEqual(self.count(), 0)


if __name__ == "__main__":
    unittest.main()
