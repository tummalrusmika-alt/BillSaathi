function BillTable({ items = [] }) {
  return (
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
          <tr key={index}>
            <td>{item.description}</td>
            <td>{item.date}</td>
            <td>{item.quantity}</td>
            <td>{item.rate}</td>
            <td>{item.amount}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export default BillTable;