"""Performance gates for the order dashboard API (verifier-owned).

These tests count the number of SQL statements executed while serving a single
list request. The initial workspace fails them (N+1: ~2 queries per order plus
the full table load). Any implementation that keeps the functional contract and
serves the list in a constant number of statements passes, regardless of how it
is written (JOIN, aggregation, denormalization, caching, ...).
"""
import pytest
from sqlalchemy import event

from app.db import engine

QUERY_BUDGET = 3  # list request: at most 3 statements (e.g. count + page + data)


@pytest.fixture()
def qcounter():
    counter = {"n": 0}

    def _on_execute(conn, cursor, statement, parameters, context, executemany):
        counter["n"] += 1

    event.listen(engine, "before_cursor_execute", _on_execute)
    yield counter
    event.remove(engine, "before_cursor_execute", _on_execute)


def _count_list(client, counter, **params):
    counter["n"] = 0
    r = client.get("/api/orders", params=params)
    assert r.status_code == 200
    return counter["n"], r.json()


def test_list_uses_constant_number_of_queries(client, qcounter):
    n, body = _count_list(client, qcounter)
    assert body["total"] == 600
    assert n <= QUERY_BUDGET, (
        f"listing 50 orders executed {n} SQL statements; budget is {QUERY_BUDGET}. "
        "This is the N+1 pattern the task asks you to remove."
    )


def test_filtered_list_uses_constant_number_of_queries(client, qcounter):
    n, body = _count_list(client, qcounter, q="od-2026-001", limit=20)
    assert body["total"] > 0
    assert n <= QUERY_BUDGET, f"filtered list executed {n} SQL statements (budget {QUERY_BUDGET})"


def test_detail_uses_constant_number_of_queries(client, qcounter):
    qcounter["n"] = 0
    r = client.get("/api/orders/2")
    assert r.status_code == 200
    assert qcounter["n"] <= 3, f"detail executed {qcounter['n']} statements (budget 3)"
