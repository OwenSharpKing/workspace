import { useEffect, useState } from "react";
import { fetchOrderDetail } from "./api";

// NOTE (initial implementation): this row fetches its own detail on mount.
// The list response already contains item_count/total_amount, but this row
// still performs an extra request per order (N+1 request waterfall on the
// client). It is also not memoized, so every parent render re-renders all rows.
export default function OrderRow({ order }) {
  const [detail, setDetail] = useState(null);

  useEffect(() => {
    let cancelled = false;
    fetchOrderDetail(order.id)
      .then((d) => {
        if (!cancelled) setDetail(d);
      })
      .catch(() => {
        /* detail is decorative in the initial version */
      });
    return () => {
      cancelled = true;
    };
  }, [order.id]);

  return (
    <li data-testid={`order-${order.id}`}>
      <span className="code">{order.code}</span>{" "}
      <span className="customer">{order.customer?.name ?? "-"}</span>
      <span className="count"> · {detail ? detail.items.length : order.item_count} 个明细</span>
      <span className="total"> · ¥{order.total_amount.toFixed(2)}</span>
    </li>
  );
}
