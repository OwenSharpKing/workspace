import React from "react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor, fireEvent } from "@testing-library/react";
import App from "../src/App.jsx";

const order = (id, code, name, city, count, total) => ({
  id,
  code,
  status: "paid",
  created_at: "2026-12-01T10:00:00",
  customer: { id: 1, name, city },
  item_count: count,
  total_amount: total,
  items: [{ id: 1, sku: "SKU-101", name: "A4 复印纸 500 张", qty: 2, unit_price: 23.5, line_total: 47 }],
});

beforeEach(() => {
  vi.restoreAllMocks();
});

describe("order dashboard (functional)", () => {
  it("renders rows from the list endpoint", async () => {
    global.fetch = vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/api/orders/")) {
        return { ok: true, json: async () => order(1, "OD-2026-0001", "王明", "上海", 3, 123.45) };
      }
      return {
        ok: true,
        json: async () => ({ total: 1, items: [order(1, "OD-2026-0001", "王明", "上海", 3, 123.45)] }),
      };
    });

    render(<App />);
    await waitFor(() => expect(screen.getByTestId("order-1")).toBeTruthy());
    expect(screen.getByText("OD-2026-0001")).toBeTruthy();
    expect(screen.getByText("王明")).toBeTruthy();
    expect(screen.getByText(/¥123\.45/)).toBeTruthy();
  });

  it("passes the search term to the list endpoint and renders matches", async () => {
    const calls = [];
    global.fetch = vi.fn(async (url) => {
      const u = String(url);
      calls.push(u);
      if (u.includes("/api/orders/")) {
        return { ok: true, json: async () => order(2, "OD-2026-0002", "李静", "杭州", 2, 88.0) };
      }
      const hasQ = u.includes("q=");
      const items = hasQ ? [order(2, "OD-2026-0002", "李静", "杭州", 2, 88.0)] : [order(1, "OD-2026-0001", "王明", "上海", 1, 23.5)];
      return { ok: true, json: async () => ({ total: items.length, items }) };
    });

    render(<App />);
    await waitFor(() => expect(screen.getByTestId("order-1")).toBeTruthy());

    fireEvent.change(screen.getByLabelText("search"), { target: { value: "李" } });
    await waitFor(() => expect(screen.getByTestId("order-2")).toBeTruthy());
    expect(calls.some((u) => u.includes("q="))).toBe(true);
  });

  it("shows an alert when the API fails", async () => {
    global.fetch = vi.fn(async () => ({ ok: false, status: 500, json: async () => ({}) }));
    render(<App />);
    await waitFor(() => expect(screen.getByRole("alert")).toBeTruthy());
  });
});
