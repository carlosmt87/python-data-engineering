"""
Shared data generator for the "Python for Data Engineering" notebook series.

Generates consistent, realistic ecommerce event data used across all notebooks.
All data is generated programmatically — no external downloads required.

Usage:
    from data_generator import generate_events, generate_users, generate_products
    events = generate_events(n=10_000)
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import io
import json
import random
import string
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Seed for reproducibility
# ---------------------------------------------------------------------------
SEED = 42
_rng = random.Random(SEED)

# ---------------------------------------------------------------------------
# Reference / lookup data
# ---------------------------------------------------------------------------

PRODUCT_CATALOG: list[dict[str, Any]] = [
    {"product_id": "PROD-001", "name": "Wireless Mouse", "category": "Electronics", "price": 29.99, "weight_kg": 0.15},
    {"product_id": "PROD-002", "name": "Mechanical Keyboard", "category": "Electronics", "price": 89.99, "weight_kg": 0.85},
    {"product_id": "PROD-003", "name": "USB-C Hub", "category": "Electronics", "price": 49.99, "weight_kg": 0.12},
    {"product_id": "PROD-004", "name": "Monitor Stand", "category": "Furniture", "price": 79.99, "weight_kg": 3.20},
    {"product_id": "PROD-005", "name": "Desk Lamp", "category": "Furniture", "price": 34.99, "weight_kg": 1.10},
    {"product_id": "PROD-006", "name": "Notebook (A5)", "category": "Stationery", "price": 12.99, "weight_kg": 0.25},
    {"product_id": "PROD-007", "name": "Gel Pen Set", "category": "Stationery", "price": 8.99, "weight_kg": 0.10},
    {"product_id": "PROD-008", "name": "Laptop Backpack", "category": "Accessories", "price": 59.99, "weight_kg": 0.95},
    {"product_id": "PROD-009", "name": "Webcam HD", "category": "Electronics", "price": 69.99, "weight_kg": 0.20},
    {"product_id": "PROD-010", "name": "Standing Desk Mat", "category": "Furniture", "price": 44.99, "weight_kg": 2.00},
    {"product_id": "PROD-011", "name": "Cable Organizer", "category": "Accessories", "price": 14.99, "weight_kg": 0.30},
    {"product_id": "PROD-012", "name": "Screen Cleaner Kit", "category": "Accessories", "price": 9.99, "weight_kg": 0.20},
    {"product_id": "PROD-013", "name": "Ergonomic Chair Cushion", "category": "Furniture", "price": 39.99, "weight_kg": 0.80},
    {"product_id": "PROD-014", "name": "Bluetooth Speaker", "category": "Electronics", "price": 45.99, "weight_kg": 0.55},
    {"product_id": "PROD-015", "name": "Whiteboard Markers", "category": "Stationery", "price": 6.99, "weight_kg": 0.08},
]

EVENT_TYPES = ["page_view", "add_to_cart", "remove_from_cart", "purchase", "search", "wishlist"]
EVENT_WEIGHTS = [0.45, 0.20, 0.05, 0.15, 0.10, 0.05]

REGIONS = ["us-east", "us-west", "eu-west", "eu-central", "ap-southeast", "ap-northeast"]
REGION_WEIGHTS = [0.30, 0.20, 0.15, 0.12, 0.13, 0.10]

PLATFORMS = ["web", "ios", "android"]
PLATFORM_WEIGHTS = [0.50, 0.25, 0.25]

FIRST_NAMES = [
    "Alice", "Bob", "Carlos", "Diana", "Eve", "Frank", "Grace", "Hank",
    "Iris", "Jack", "Karen", "Leo", "Mona", "Nick", "Olivia", "Paul",
    "Quinn", "Rita", "Sam", "Tina", "Uma", "Vic", "Wendy", "Xander",
    "Yara", "Zane",
]

LAST_NAMES = [
    "Smith", "Johnson", "Lee", "Martinez", "Chen", "Kumar", "Nguyen",
    "Müller", "García", "Rossi", "Tanaka", "Silva", "Andersson",
    "Dubois", "O'Brien",
]

SEARCH_TERMS = [
    "keyboard", "mouse", "desk", "monitor", "usb", "cable", "lamp",
    "backpack", "chair", "speaker", "webcam", "pen", "notebook", "organizer",
]


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def _random_email(first: str, last: str, rng: random.Random) -> str:
    domains = ["example.com", "testmail.org", "mockmail.io", "fakesite.net"]
    sep = rng.choice([".", "_", ""])
    num = rng.randint(1, 999)
    return f"{first.lower()}{sep}{last.lower()}{num}@{rng.choice(domains)}"


def _random_timestamp(
    start: datetime,
    end: datetime,
    rng: random.Random,
) -> datetime:
    delta = end - start
    random_seconds = rng.randint(0, int(delta.total_seconds()))
    return start + timedelta(seconds=random_seconds)


def _deterministic_uuid(seed_str: str) -> str:
    """Generate a deterministic UUID-like string from a seed."""
    h = hashlib.md5(seed_str.encode()).hexdigest()
    return f"{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:32]}"


# ---------------------------------------------------------------------------
# Public generators
# ---------------------------------------------------------------------------

def generate_users(n: int = 200, *, seed: int = SEED) -> list[dict[str, Any]]:
    """Generate *n* fake user records."""
    rng = random.Random(seed)
    users: list[dict[str, Any]] = []
    for i in range(n):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        user = {
            "user_id": _deterministic_uuid(f"user-{i}"),
            "first_name": first,
            "last_name": last,
            "email": _random_email(first, last, rng),
            "region": rng.choices(REGIONS, weights=REGION_WEIGHTS, k=1)[0],
            "signup_date": _random_timestamp(
                datetime(2022, 1, 1, tzinfo=timezone.utc),
                datetime(2024, 6, 1, tzinfo=timezone.utc),
                rng,
            ).strftime("%Y-%m-%d"),
            "is_premium": rng.random() < 0.20,
        }
        users.append(user)
    return users


def generate_products() -> list[dict[str, Any]]:
    """Return the static product catalog."""
    return [p.copy() for p in PRODUCT_CATALOG]


def generate_events(
    n: int = 10_000,
    *,
    users: list[dict[str, Any]] | None = None,
    seed: int = SEED,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
) -> list[dict[str, Any]]:
    """Generate *n* ecommerce event records.

    Parameters
    ----------
    n : int
        Number of events to generate.
    users : list or None
        Pre-generated user list. If None, 200 users are created automatically.
    seed : int
        Random seed for reproducibility.
    start_date, end_date : datetime or None
        Time window for events. Defaults to 2024-01-01 → 2024-12-31.
    """
    rng = random.Random(seed)
    if users is None:
        users = generate_users(seed=seed)
    if start_date is None:
        start_date = datetime(2024, 1, 1, tzinfo=timezone.utc)
    if end_date is None:
        end_date = datetime(2024, 12, 31, 23, 59, 59, tzinfo=timezone.utc)

    events: list[dict[str, Any]] = []
    for i in range(n):
        user = rng.choice(users)
        event_type = rng.choices(EVENT_TYPES, weights=EVENT_WEIGHTS, k=1)[0]
        product = rng.choice(PRODUCT_CATALOG)
        ts = _random_timestamp(start_date, end_date, rng)

        event: dict[str, Any] = {
            "event_id": _deterministic_uuid(f"event-{i}-{seed}"),
            "timestamp": ts.isoformat(),
            "user_id": user["user_id"],
            "event_type": event_type,
            "product_id": product["product_id"],
            "product_name": product["name"],
            "category": product["category"],
            "price": product["price"],
            "quantity": rng.randint(1, 5) if event_type in ("add_to_cart", "purchase") else 0,
            "region": user["region"],
            "platform": rng.choices(PLATFORMS, weights=PLATFORM_WEIGHTS, k=1)[0],
            "session_id": _deterministic_uuid(f"session-{user['user_id']}-{ts.date()}"),
        }

        # Add search-specific field
        if event_type == "search":
            event["search_term"] = rng.choice(SEARCH_TERMS)

        events.append(event)

    # Sort chronologically
    events.sort(key=lambda e: e["timestamp"])
    return events


def generate_raw_log_lines(n: int = 500, *, seed: int = SEED) -> list[str]:
    """Generate raw Apache-style log lines for parsing exercises.

    Example line:
    192.168.1.42 - alice [15/Mar/2024:10:22:33 +0000] "GET /products/PROD-003 HTTP/1.1" 200 1234
    """
    rng = random.Random(seed)
    methods = ["GET", "POST", "PUT", "DELETE"]
    method_weights = [0.70, 0.15, 0.10, 0.05]
    status_codes = [200, 200, 200, 301, 404, 500]
    paths = [
        "/",
        "/products",
        "/cart",
        "/checkout",
        "/api/v1/events",
        "/api/v1/users",
        "/search",
        "/login",
        "/register",
    ] + [f"/products/{p['product_id']}" for p in PRODUCT_CATALOG]

    lines: list[str] = []
    base = datetime(2024, 3, 15, 8, 0, 0, tzinfo=timezone.utc)
    for i in range(n):
        ip = f"192.168.{rng.randint(1,10)}.{rng.randint(1,254)}"
        user = rng.choice(FIRST_NAMES).lower()
        ts = base + timedelta(seconds=i * rng.randint(1, 30))
        ts_str = ts.strftime("%d/%b/%Y:%H:%M:%S +0000")
        method = rng.choices(methods, weights=method_weights, k=1)[0]
        path = rng.choice(paths)
        status = rng.choice(status_codes)
        size = rng.randint(200, 15000)
        lines.append(f'{ip} - {user} [{ts_str}] "{method} {path} HTTP/1.1" {status} {size}')
    return lines


# ---------------------------------------------------------------------------
# File writers — convenience functions for notebooks
# ---------------------------------------------------------------------------

def write_events_csv(path: str | Path, events: list[dict[str, Any]]) -> Path:
    """Write events to a CSV file and return the path."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    if not events:
        return p
    fieldnames = list(events[0].keys())
    with open(p, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(events)
    return p


def write_events_jsonl(path: str | Path, events: list[dict[str, Any]], *, compress: bool = False) -> Path:
    """Write events as JSONL (optionally gzip-compressed)."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    opener = gzip.open if compress else open
    mode = "wt" if compress else "w"
    with opener(p, mode) as f:  # type: ignore[call-overload]
        for event in events:
            f.write(json.dumps(event) + "\n")
    return p


def write_events_json(path: str | Path, events: list[dict[str, Any]]) -> Path:
    """Write events as a JSON array."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w") as f:
        json.dump(events, f, indent=2)
    return p


def write_users_json(path: str | Path, users: list[dict[str, Any]] | None = None) -> Path:
    """Write users to a JSON file."""
    if users is None:
        users = generate_users()
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w") as f:
        json.dump(users, f, indent=2)
    return p


def write_log_file(path: str | Path, n: int = 500, *, seed: int = SEED) -> Path:
    """Write raw log lines to a text file."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    lines = generate_raw_log_lines(n=n, seed=seed)
    p.write_text("\n".join(lines) + "\n")
    return p


# ---------------------------------------------------------------------------
# Quick self-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    users = generate_users(10)
    products = generate_products()
    events = generate_events(100, users=users)
    logs = generate_raw_log_lines(10)

    print(f"Generated {len(users)} users, {len(products)} products, "
          f"{len(events)} events, {len(logs)} log lines")
    print("\nSample event:")
    print(json.dumps(events[0], indent=2))
    print("\nSample log line:")
    print(logs[0])
