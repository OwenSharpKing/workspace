"""Order dashboard API (initial workspace).

This is the *initial* implementation shipped with the task. It is functionally
correct but intentionally inefficient: listing orders performs an N+1 pattern
(one query per order for the customer and one more for its items), and all
filtering/pagination is done in Python after loading every row.

Your job (see README) is to keep the observable behaviour identical while
removing the N+1 pattern (the verifier counts SQL statements per request).
"""
from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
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


def _order_summary(db: Session, order: Order) -> dict:
    # N+1: one extra query for the customer ...
    customer: Customer | None = db.get(Customer, order.customer_id)
    # ... and another one for the items of this order.
    items: list[Item] = (
        db.query(Item).filter(Item.order_id == order.id).all()
    )
    total = sum(i.qty * i.unit_price for i in items)
    return {
        "id": order.id,
        "code": order.code,
        "status": order.status,
        "created_at": order.created_at.isoformat(),
        "customer": {
            "id": customer.id,
            "name": customer.name,
            "city": customer.city,
        } if customer else None,
        "item_count": len(items),
        "total_amount": round(total, 2),
    }


@app.get("/api/orders")
def list_orders(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    q: str | None = Query(None),
    db: Session = Depends(get_session),
):
    # Load everything, then filter and paginate in Python.
    orders = db.query(Order).order_by(Order.created_at.desc(), Order.id.desc()).all()
    summaries = [_order_summary(db, o) for o in orders]
    if q:
        needle = q.lower()
        summaries = [
            s
            for s in summaries
            if needle in s["code"].lower()
            or (s["customer"] and needle in s["customer"]["name"].lower())
        ]
    return {
        "total": len(summaries),
        "items": summaries[offset : offset + limit],
    }


@app.get("/api/orders/{order_id}")
def get_order(order_id: int, db: Session = Depends(get_session)):
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    summary = _order_summary(db, order)
    items = db.query(Item).filter(Item.order_id == order.id).all()
    summary["items"] = [
        {
            "id": i.id,
            "sku": i.sku,
            "name": i.name,
            "qty": i.qty,
            "unit_price": i.unit_price,
            "line_total": round(i.qty * i.unit_price, 2),
        }
        for i in items
    ]
    return summary


@app.get("/healthz")
def healthz():
    return {"ok": True}
