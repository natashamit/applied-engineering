"""Small, illustrative event-consumer persistence layer."""

import json
import sqlite3
from datetime import datetime

FIELDS = {"event_id", "customer_id", "event_type", "occurred_at"}
TYPES = {"purchase", "signup", "subscription_cancelled"}


def canonicalize(event):
    if not isinstance(event, dict) or set(event) != FIELDS:
        raise ValueError("Event must contain exactly the required fields")
    if any(not isinstance(value, str) or not value.strip() for value in event.values()):
        raise ValueError("All event fields must be nonempty strings")
    if event["event_type"] not in TYPES:
        raise ValueError("Unsupported event type")
    try:
        timestamp = datetime.fromisoformat(event["occurred_at"].replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("Invalid timestamp") from exc
    if timestamp.tzinfo is None:
        raise ValueError("Timestamp must include its time zone")
    return json.dumps(event, sort_keys=True, separators=(",", ":"))


def initialize(connection):
    connection.execute(
        "CREATE TABLE IF NOT EXISTS events (event_id TEXT PRIMARY KEY, "
        "payload TEXT NOT NULL)"
    )
    connection.commit()


def ingest(connection: sqlite3.Connection, event):
    payload = canonicalize(event)
    with connection:
        cursor = connection.execute(
            "INSERT INTO events (event_id, payload) VALUES (?, ?) "
            "ON CONFLICT(event_id) DO NOTHING",
            (event["event_id"], payload),
        )
        if cursor.rowcount == 1:
            return "stored"
        existing = connection.execute(
            "SELECT payload FROM events WHERE event_id = ?", (event["event_id"],)
        ).fetchone()
        if existing[0] != payload:
            raise ValueError("Event ID already used for different content")
        return "duplicate"
