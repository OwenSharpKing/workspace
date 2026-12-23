import { memo } from "react";

// Reference solution: rows render purely from the list payload.
// They perform no network requests and are memoized so parent re-renders do
// not re-render every row unless its props change.
function OrderRow({ order }) {
  return (
    <li data-testid={`order-${order.id}`}>
      <span className="code">{order.code}</span>{" "}
      <span className="customer">{order.customer?.name ?? "-"}</span>
      <span className="count"> · {order.item_count} 个明细</span>
      <span className="total"> · ¥{order.total_amount.toFixed(2)}</span>
    </li>
  );
}

export default memo(OrderRow);
