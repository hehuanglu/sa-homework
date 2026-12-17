import sqlite3
from pathlib import Path
from common import consume

Path(".state").mkdir(exist_ok=True)
db = sqlite3.connect(".state/tuition.sqlite3")
db.execute("CREATE TABLE IF NOT EXISTS payments (id TEXT PRIMARY KEY, student TEXT, amount INTEGER)")
db.commit()
UNIT_PRICE = 500_000


def handle(event):
    amount = event["credits"] * UNIT_PRICE
    with db:
        inserted = db.execute("INSERT OR IGNORE INTO payments VALUES (?, ?, ?)",
                              (event["id"], event["student"], amount)).rowcount
    total = db.execute("SELECT SUM(amount) FROM payments WHERE student = ?", (event["student"],)).fetchone()[0] or 0
    if inserted:
        print(f"[{event['id']}] SV {event['student']}: +{amount:,} đ; tổng {total:,} đ", flush=True)
    else:
        print(f"[{event['id']}] Thông báo trùng, bỏ qua; tổng SV {event['student']}: {total:,} đ", flush=True)


if __name__ == "__main__":
    try:
        consume("tuition", handle)
    finally:
        db.close()
