const BASE = import.meta.env?.VITE_API_BASE || "";

export async function fetchOrders(q) {
  const qs = new URLSearchParams();
  if (q) qs.set("q", q);
  qs.set("limit", "50");
  const res = await fetch(`${BASE}/api/orders?${qs.toString()}`);
  if (!res.ok) throw new Error(`GET /api/orders failed: ${res.status}`);
  return res.json();
}

export async function fetchOrderDetail(orderId) {
  const res = await fetch(`${BASE}/api/orders/${orderId}`);
  if (!res.ok) throw new Error(`GET /api/orders/${orderId} failed: ${res.status}`);
  return res.json();
}
