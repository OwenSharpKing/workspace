"""Deterministic demo data (fully synthetic, no real customers or production data)."""
from __future__ import annotations

import random
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models import Customer, Item, Order

CITIES = ["上海", "杭州", "苏州", "成都", "武汉", "南京", "青岛", "西安"]
SURNAMES = ["王", "李", "张", "刘", "陈", "杨", "赵", "黄", "周", "吴"]
GIVEN = ["明", "静", "磊", "婷", "涛", "晨", "欣", "可", "宇", "然"]
SKUS = [
    ("SKU-101", "A4 复印纸 500 张", 23.5),
    ("SKU-102", "黑色签字笔 12 支", 18.0),
    ("SKU-103", "桌面收纳盒", 35.0),
    ("SKU-104", "USB-C 数据线 2m", 29.9),
    ("SKU-105", "无线鼠标", 89.0),
    ("SKU-106", "显示器支架", 159.0),
    ("SKU-107", "64G U盘", 49.0),
    ("SKU-108", "笔记本 A5", 12.5),
]


def seed_database(db: Session) -> None:
    rng = random.Random(20261223)
    customers = []
    for i in range(120):
        c = Customer(
            id=i + 1,
            name=f"{rng.choice(SURNAMES)}{rng.choice(GIVEN)}{rng.choice(GIVEN)}",
            city=rng.choice(CITIES),
        )
        customers.append(c)
    db.add_all(customers)

    orders = []
    items = []
    base = datetime(2026, 11, 1, 9, 0, 0)
    for oid in range(1, 601):
        cust = rng.choice(customers)
        o = Order(
            id=oid,
            code=f"OD-2026-{oid:04d}",
            status=rng.choice(["paid", "shipped", "done"]),
            created_at=base + timedelta(hours=oid * 3),
            customer_id=cust.id,
        )
        orders.append(o)
        n_items = rng.randint(1, 12)
        for k in range(n_items):
            sku, name, price = rng.choice(SKUS)
            items.append(
                Item(
                    order_id=oid,
                    sku=sku,
                    name=name,
                    qty=rng.randint(1, 5),
                    unit_price=price,
                )
            )
    db.add_all(orders)
    db.add_all(items)
    db.commit()
