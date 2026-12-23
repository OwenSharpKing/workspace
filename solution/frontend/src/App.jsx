import { useEffect, useMemo, useState } from "react";
import { fetchOrders } from "./api";
import OrderRow from "./OrderRow";

// Reference solution: one request per search term, zero per-row requests,
// and local filtering via useMemo for the no-term case.
export default function App() {
  const [q, setQ] = useState("");
  const [orders, setOrders] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;
    fetchOrders(q)
      .then((data) => {
        if (!cancelled) setOrders(data.items);
      })
      .catch((e) => {
        if (!cancelled) setError(e.message);
      });
    return () => {
      cancelled = true;
    };
  }, [q]);

  const visible = useMemo(() => {
    const needle = q.trim().toLowerCase();
    if (!needle) return orders;
    return orders.filter(
      (o) =>
        o.code.toLowerCase().includes(needle) ||
        (o.customer?.name ?? "").toLowerCase().includes(needle)
    );
  }, [orders, q]);

  return (
    <main>
      <h1>订单看板</h1>
      <input
        aria-label="search"
        placeholder="按单号或客户名筛选"
        value={q}
        onChange={(e) => setQ(e.target.value)}
      />
      {error ? <p role="alert">{error}</p> : null}
      <ul>
        {visible.map((o) => (
          <OrderRow key={o.id} order={o} />
        ))}
      </ul>
    </main>
  );
}
