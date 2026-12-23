import { useEffect, useState } from "react";
import { fetchOrders } from "./api";
import OrderRow from "./OrderRow";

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
        {orders.map((o) => (
          <OrderRow key={o.id} order={o} />
        ))}
      </ul>
    </main>
  );
}
