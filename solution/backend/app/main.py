"""Order dashboard API — reference solution.

Changes vs the initial workspace (behaviour is identical):

1. `list_orders` no longer loads every row and then issues 2 queries per order.
   A single JOIN + GROUP BY query returns one page of summaries together with
   `item_count` and `total_amount`; a second query cheaply counts the filtered
   rows. 2 statements per request instead of O(N).
2. `get_order` fetches the order + customer in one query and the items in a
   second one (the duplicated summary queries from the initial version are gone).
3. Filtering and pagination happen in SQL, so the cost no longer scales with
   the number of orders in the table.
"""
from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.db import get_session, init_db
from app.models import Customer, Item, Order

app = FastAPI(title="Order Dashboard API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup() -> None:
    init_db()


def _filtered_pairs(q: str | None):
    """Base selectable of (order fields, customer, aggregates) with optional filter."""
    stmt = (
        select(
            Order.id,
            Order.code,
            Order.status,
            Order.created_at,
            Customer.id.label("customer_id"),
            Customer.name.label("customer_name"),
            Customer.city.label("customer_city"),
            func.count(Item.id).label("item_count"),
            func.coalesce(func.sum(Item.qty * Item.unit_price), 0.0).label("total_amount"),
        )
        .join(Customer, Customer.id == Order.customer_id)
        .outerjoin(Item, Item.order_id == Order.id)
        .group_by(
            Order.id,
            Order.code,
            Order.status,
            Order.created_at,
            Customer.id,
            Customer.name,
            Customer.city,
        )
    )
    if q:
        needle = f"%{q}%"
        stmt = stmt.where(or_(Order.code.ilike(needle), Customer.name.ilike(needle)))
    return stmt


def _row_to_summary(row) -> dict:
    return {
        "id": row.id,
        "code": row.code,
        "status": row.status,
        "created_at": row.created_at.isoformat(),
        "customer": {
            "id": row.customer_id,
            "name": row.customer_name,
            "city": row.customer_city,
        },
        "item_count": int(row.item_count or 0),
        "total_amount": round(float(row.total_amount or 0.0), 2),
    }


@app.get("/api/orders")
def list_orders(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    q: str | None = Query(None),
    db: Session = Depends(get_session),
):
    base = _filtered_pairs(q)
    total = db.execute(
        select(func.count()).select_from(base.subquery())
    ).scalar_one()
    rows = db.execute(
        base.order_by(Order.created_at.desc(), Order.id.desc())
        .limit(limit)
        .offset(offset)
    ).all()
    return {"total": int(total), "items": [_row_to_summary(r) for r in rows]}


@app.get("/api/orders/{order_id}")
def get_order(order_id: int, db: Session = Depends(get_session)):
    row = db.execute(
        select(
            Order.id,
            Order.code,
            Order.status,
            Order.created_at,
            Customer.id.label("customer_id"),
            Customer.name.label("customer_name"),
            Customer.city.label("customer_city"),
        )
        .join(Customer, Customer.id == Order.customer_id)
        .where(Order.id == order_id)
    ).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Order not found")

    items = db.execute(
        select(Item)
        .where(Item.order_id == order_id)
        .order_by(Item.id)
    ).scalars().all()

    total = sum(i.qty * i.unit_price for i in items)
    return {
        "id": row.id,
        "code": row.code,
        "status": row.status,
        "created_at": row.created_at.isoformat(),
        "customer": {
            "id": row.customer_id,
            "name": row.customer_name,
            "city": row.customer_city,
        },
        "item_count": len(items),
        "total_amount": round(total, 2),
        "items": [
            {
                "id": i.id,
                "sku": i.sku,
                "name": i.name,
                "qty": i.qty,
                "unit_price": i.unit_price,
                "line_total": round(i.qty * i.unit_price, 2),
            }
            for i in items
        ],
    }


@app.get("/healthz")
def healthz():
    return {"ok": True}
