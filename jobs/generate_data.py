from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
RANDOM_SEED = 20260506
START_DATE = datetime(2026, 4, 1, 8, 0, 0)
DAYS = 7


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def random_ts() -> datetime:
    offset_minutes = random.randint(0, DAYS * 24 * 60 - 1)
    return START_DATE + timedelta(minutes=offset_minutes)


def build_users() -> list[dict]:
    cities = ["Beijing", "Shanghai", "Shenzhen", "Hangzhou", "Chengdu", "Wuhan"]
    genders = ["F", "M", "U"]
    age_bands = ["18-24", "25-30", "31-40", "41+"]

    rows = []
    for idx in range(1, 501):
        register_date = START_DATE.date() - timedelta(days=random.randint(1, 365))
        rows.append(
            {
                "user_id": f"u{idx:05d}",
                "register_date": register_date.isoformat(),
                "city": random.choice(cities),
                "gender": random.choice(genders),
                "age_band": random.choice(age_bands),
            }
        )
    return rows


def build_products() -> list[dict]:
    categories = ["phone", "beauty", "snack", "sports", "home", "book", "fashion", "office"]
    brands = ["North", "River", "Nova", "Peak", "Mango", "Cedar"]

    rows = []
    for idx in range(1, 121):
        base_price = round(random.uniform(18, 899), 2)
        rows.append(
            {
                "sku_id": f"sku{idx:04d}",
                "category": random.choice(categories),
                "brand": random.choice(brands),
                "price": base_price,
            }
        )
    return rows


def build_events(users: list[dict], products: list[dict]) -> list[dict]:
    event_types = ["view"] * 72 + ["cart"] * 15 + ["favorite"] * 8 + ["purchase"] * 5
    channels = ["app", "web", "search", "campaign", "recommendation"]

    rows = []
    for idx in range(1, 5001):
        user = random.choice(users)
        product = random.choice(products)
        ts = random_ts()
        rows.append(
            {
                "event_id": f"e{idx:07d}",
                "user_id": user["user_id"],
                "sku_id": product["sku_id"],
                "event_type": random.choice(event_types),
                "event_ts": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "session_id": f"s{user['user_id']}-{ts.strftime('%Y%m%d')}-{random.randint(1, 8)}",
                "channel": random.choice(channels),
            }
        )
    return rows


def build_orders(users: list[dict], products: list[dict]) -> list[dict]:
    statuses = ["paid"] * 86 + ["refunded"] * 8 + ["canceled"] * 6

    rows = []
    for idx in range(1, 901):
        user = random.choice(users)
        product = random.choice(products)
        quantity = random.randint(1, 4)
        discount = random.choice([1.0, 0.98, 0.95, 0.9, 0.85])
        pay_amount = round(float(product["price"]) * quantity * discount, 2)
        rows.append(
            {
                "order_id": f"o{idx:07d}",
                "user_id": user["user_id"],
                "sku_id": product["sku_id"],
                "order_ts": random_ts().strftime("%Y-%m-%d %H:%M:%S"),
                "quantity": quantity,
                "pay_amount": pay_amount,
                "status": random.choice(statuses),
            }
        )
    return rows


def main() -> None:
    random.seed(RANDOM_SEED)
    users = build_users()
    products = build_products()
    events = build_events(users, products)
    orders = build_orders(users, products)

    write_csv(RAW_DIR / "users.csv", ["user_id", "register_date", "city", "gender", "age_band"], users)
    write_csv(RAW_DIR / "products.csv", ["sku_id", "category", "brand", "price"], products)
    write_csv(
        RAW_DIR / "events.csv",
        ["event_id", "user_id", "sku_id", "event_type", "event_ts", "session_id", "channel"],
        events,
    )
    write_csv(
        RAW_DIR / "orders.csv",
        ["order_id", "user_id", "sku_id", "order_ts", "quantity", "pay_amount", "status"],
        orders,
    )

    print("Generated raw data:")
    print(f"- users:    {len(users)} rows")
    print(f"- products: {len(products)} rows")
    print(f"- events:   {len(events)} rows")
    print(f"- orders:   {len(orders)} rows")
    print(f"Output directory: {RAW_DIR}")


if __name__ == "__main__":
    main()
