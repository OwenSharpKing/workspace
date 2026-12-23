import React from "react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor, fireEvent } from "@testing-library/react";
import App from "../src/App.jsx";

const MAX_REQUESTS_INITIAL_RENDER = 2; // one list request (+ optional count); no per-row fetches
const MAX_REQUESTS_PER_SEARCH = 2; // one new list request per search term change

function makeOrder(id) {
  return {
    id,
    code: `OD-2026-${String(id).padStart(4, "0")}`,
    status: "paid",
    created_at: "2026-12-01T10:00:00",
    customer: { id: (id % 120) + 1, name: id % 2 ? "王明" : "李静", city: "上海" },
    item_count: 3,
    total_amount: 123.45,
    items: [
      { id: 1, sku: "SKU-101", name: "A4 复印纸 500 张", qty: 2, unit_price: 23.5, line_total: 47 },
    ],
  };
}

beforeEach(() => {
  vi.restoreAllMocks();
});

describe("frontend performance gates (verifier)", () => {
  it("initial render must not fire one request per order (N+1 request waterfall)", async () => {
    const calls = [];
    global.fetch = vi.fn(async (url) => {
      const u = String(url);
      calls.push(u);
      if (/\/api\/orders\/\d+/.test(u)) {
        const id = Number(u.match(/\/api\/orders\/(\d+)/)[1]);
        return { ok: true, json: async () => makeOrder(id) };
      }
      const items = Array.from({ length: 50 }, (_, i) => makeOrder(50 - i));
      return { ok: true, json: async () => ({ total: 600, items }) };
    });

    render(<App />);
    await waitFor(() => expect(screen.getByTestId("order-50")).toBeTruthy());
    // give stray effects time to settle
    await new Promise((r) => setTimeout(r, 50));

    const listCalls = calls.filter((u) => u.includes("/api/orders"));
    expect(listCalls.length).toBeLessThanOrEqual(
      MAX_REQUESTS_INITIAL_RENDER,
      `initial render issued ${listCalls.length} API requests; budget is ${MAX_REQUESTS_INITIAL_RENDER}. `
        + "The row components fetch their own detail on mount (client-side N+1). "
        + "Render rows from the list payload instead."
    );
  });

  it("typing a search term must not re-fetch every row", async () => {
    const calls = [];
    global.fetch = vi.fn(async (url) => {
      const u = String(url);
      calls.push(u);
      if (/\/api\/orders\/\d+/.test(u)) {
        const id = Number(u.match(/\/api\/orders\/(\d+)/)[1]);
        return { ok: true, json: async () => makeOrder(id) };
      }
      const items = u.includes("q=")
        ? Array.from({ length: 10 }, (_, i) => makeOrder(61 + i))
        : Array.from({ length: 50 }, (_, i) => makeOrder(50 - i));
      return { ok: true, json: async () => ({ total: 600, items }) };
    });

    render(<App />);
    await waitFor(() => expect(screen.getByTestId("order-50")).toBeTruthy());
    await new Promise((r) => setTimeout(r, 50));

    const before = calls.length;
    fireEvent.change(screen.getByLabelText("search"), { target: { value: "李" } });
    await waitFor(() => expect(screen.getByTestId("order-62")).toBeTruthy());
    await new Promise((r) => setTimeout(r, 120));

    const added = calls.length - before;
    expect(added).toBeLessThanOrEqual(
      MAX_REQUESTS_PER_SEARCH,
      `a single search keystroke caused ${added} API requests; budget is ${MAX_REQUESTS_PER_SEARCH}. `
        + "Filtering must not trigger per-row fetches."
    );
  });
});
