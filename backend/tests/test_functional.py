"""Functional acceptance tests for the order dashboard API.

These describe the observable contract the task must keep. They do NOT test
performance; see the verifier for the performance gates.
"""


def test_healthz(client):
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json() == {"ok": True}


def test_list_orders_shape(client):
    r = client.get("/api/orders")
    assert r.status_code == 200
    body = r.json()
    assert set(body) >= {"total", "items"}
    assert body["total"] == 600
    assert len(body["items"]) == 50

    item = body["items"][0]
    assert set(item) >= {
        "id",
        "code",
        "status",
        "created_at",
        "customer",
        "item_count",
        "total_amount",
    }
    assert item["code"].startswith("OD-2026-")
    assert item["status"] in {"paid", "shipped", "done"}
    assert item["customer"] and set(item["customer"]) == {"id", "name", "city"}
    assert isinstance(item["item_count"], int) and 1 <= item["item_count"] <= 12
    assert isinstance(item["total_amount"], float) and item["total_amount"] > 0


def test_list_orders_desc_order_and_pagination(client):
    full = client.get("/api/orders", params={"limit": 100}).json()
    ids = [x["id"] for x in full["items"]]
    assert ids == sorted(ids, reverse=True)  # newest first (600 -> ...)

    page2 = client.get("/api/orders", params={"limit": 10, "offset": 10}).json()
    assert page2["total"] == 600
    assert [x["id"] for x in page2["items"]] == ids[10:20]


def test_query_filter_by_code(client):
    body = client.get("/api/orders", params={"q": "od-2026-060"}).json()
    assert body["total"] > 0
    assert all("060" in x["code"] or "060" in (x["customer"] or {}).get("name", "") for x in body["items"])


def test_query_filter_by_customer_name_is_case_insensitive_and_paginated(client):
    base = client.get("/api/orders").json()["items"]
    surname = base[0]["customer"]["name"][0]
    body = client.get("/api/orders", params={"q": surname, "limit": 5}).json()
    assert body["total"] >= 5
    assert len(body["items"]) == 5
    for x in body["items"]:
        assert surname in x["code"].lower() or surname in x["customer"]["name"]


def test_query_no_match(client):
    body = client.get("/api/orders", params={"q": "no-such-order-xyz"}).json()
    assert body == {"total": 0, "items": []}


def test_detail_shape_and_math(client):
    r = client.get("/api/orders/1")
    assert r.status_code == 200
    d = r.json()
    assert d["id"] == 1
    assert d["code"] == "OD-2026-0001"
    assert isinstance(d["items"], list) and len(d["items"]) == d["item_count"]
    line_total_ok = True
    total = 0.0
    for it in d["items"]:
        expect = round(it["qty"] * it["unit_price"], 2)
        if abs(it["line_total"] - expect) > 1e-6:
            line_total_ok = False
        total += it["qty"] * it["unit_price"]
    assert line_total_ok
    assert abs(d["total_amount"] - round(total, 2)) <= 0.01


def test_detail_404(client):
    r = client.get("/api/orders/999999")
    assert r.status_code == 404
    assert r.json()["detail"] == "Order not found"


def test_invalid_pagination_rejected(client):
    assert client.get("/api/orders", params={"limit": 0}).status_code == 422
    assert client.get("/api/orders", params={"limit": 101}).status_code == 422
    assert client.get("/api/orders", params={"offset": -1}).status_code == 422
