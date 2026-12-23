function BillTable({ items = [] }) {
  if (!Array.isArray(items) || items.length === 0) {
    return <p>No bill items available.</p>;
  }

  return (
    <div style={{ width: "100%", overflowX: "auto" }}>
      <table>
        <thead>
          <tr>
            <th>Description</th>
            <th>Date</th>
            <th>Quantity</th>
            <th>Rate</th>
            <th>Amount</th>
          </tr>
        </thead>

        <tbody>
          {items.map((item, index) => (
            <tr key={item.id || index}>
              <td>{item.description || "—"}</td>
              <td>{item.date || "—"}</td>
              <td>{item.quantity ?? "—"}</td>
              <td>{item.rate ?? "—"}</td>
              <td>{item.amount ?? "—"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default BillTable;