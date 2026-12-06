"""Offline academic toll reference. No real identities, payments or gate control."""
import argparse
import hashlib
import json
import math
import re
import sqlite3
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PLATE = re.compile(r"[A-Z]{2}[0-9]{1,2}[A-Z]{1,3}[0-9]{4}\Z")


def normalize_plate(text):
    """Return a conventional Indian plate candidate, or None (not identity proof)."""
    candidate = re.sub(r"[\s-]+", "", text.upper())
    return candidate if PLATE.fullmatch(candidate) else None


def distance_km(start, end):
    """Great-circle distance; not distance travelled along a road."""
    points = []
    for lat, lon in (start, end):
        lat, lon = float(lat), float(lon)
        if not (math.isfinite(lat) and math.isfinite(lon)
                and -90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError("Coordinates out of range")
        points.append((math.radians(lat), math.radians(lon)))
    (lat1, lon1), (lat2, lon2) = points
    a = (math.sin((lat2-lat1)/2)**2
         + math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2)
    return 2 * 6371 * math.asin(math.sqrt(min(1, max(0, a))))


def fare_paise(km, rate_rupees):
    """Illustrative tariff; integer paise avoid floating-point wallet arithmetic."""
    try:
        distance, rate = Decimal(str(km)), Decimal(str(rate_rupees))
        if not all(x.is_finite() and 0 <= x <= 1_000_000 for x in (distance, rate)):
            raise ValueError("Distance and tariff must be finite and nonnegative")
        return int((distance * rate * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    except InvalidOperation as exc:
        raise ValueError("Invalid tariff") from exc


def connect(path=":memory:"):
    db = sqlite3.connect(path, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.executescript("""
    CREATE TABLE IF NOT EXISTS wallets (
        account TEXT PRIMARY KEY, balance INTEGER NOT NULL CHECK(balance >= 0)
    );
    CREATE TABLE IF NOT EXISTS transactions (
        event_id TEXT PRIMARY KEY, account TEXT NOT NULL, fare INTEGER NOT NULL,
        status TEXT NOT NULL, before_balance INTEGER, after_balance INTEGER,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """)
    return db


def charge(db, event_id, account, fare):
    """Atomic synthetic wallet debit. Event retries return the original decision."""
    if not isinstance(event_id, str) or not event_id.strip():
        raise ValueError("Event ID required")
    if not isinstance(account, str) or not account.strip():
        raise ValueError("Account required")
    if type(fare) is not int or not 0 <= fare <= 10**14:
        raise ValueError("Fare must be nonnegative integer paise")
    db.execute("BEGIN IMMEDIATE")
    try:
        prior = db.execute("SELECT * FROM transactions WHERE event_id=?", (event_id,)).fetchone()
        if prior:
            if prior["account"] != account or prior["fare"] != fare:
                raise ValueError("Event ID reused with different details")
            result = dict(prior)
        else:
            row = db.execute("SELECT balance FROM wallets WHERE account=?", (account,)).fetchone()
            before = row["balance"] if row else None
            after = before
            if before is None:
                status = "UNKNOWN_ACCOUNT"
            elif before < fare:
                status = "LOW_BALANCE"
            else:
                status, after = "APPROVED", before - fare
                db.execute("UPDATE wallets SET balance=? WHERE account=?", (after, account))
            db.execute("""INSERT INTO transactions
                (event_id,account,fare,status,before_balance,after_balance)
                VALUES (?,?,?,?,?,?)""", (event_id, account, fare, status, before, after))
            result = dict(db.execute("SELECT * FROM transactions WHERE event_id=?",
                                     (event_id,)).fetchone())
        db.commit()
        return result
    except BaseException:
        db.rollback()
        raise


def audit_data():
    root = ROOT / "carnumberplate-main" / "ak" / "images"
    def hashes(split):
        return [hashlib.sha256(p.read_bytes()).hexdigest()
                for p in (root / split).glob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png"}]
    train, val = hashes("training"), hashes("validation")
    return {"training_images": len(train), "validation_images": len(val),
            "shared_unique_image_hashes": len(set(train) & set(val)),
            "validation_independent": bool(train and val and not set(train) & set(val))}


def demo():
    db = connect()
    try:
        db.executemany("INSERT INTO wallets VALUES (?,?)", [("DEMO-A", 85000), ("DEMO-B", 5000)])
        km = distance_km((28.60, 77.20), (28.80, 77.20))
        print(json.dumps({"estimated_km": round(km, 3), "illustrative_fare_paise": fare_paise(km, 3)}, indent=2))
        for event, account in (("trip-1", "DEMO-A"), ("trip-2", "DEMO-B"), ("trip-1", "DEMO-A")):
            print(json.dumps(charge(db, event, account, 8000)))
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["demo", "audit-data"])
    args = parser.parse_args()
    if args.command == "demo":
        demo()
    else:
        print(json.dumps(audit_data(), indent=2))
