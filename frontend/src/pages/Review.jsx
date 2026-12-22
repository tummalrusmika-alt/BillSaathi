function Review() {
  return (
    <div className="page">
      <h1>Review Your Bill</h1>
      <p>Check the extracted details and correct any mistakes.</p>

      <table>
        <thead>
          <tr>
            <th>Description</th>
            <th>Quantity</th>
            <th>Rate</th>
            <th>Amount</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Sample item</td>
            <td>1</td>
            <td>500</td>
            <td>500</td>
          </tr>
        </tbody>
      </table>

      <button>Confirm and Check</button>
    </div>
  );
}

export default Review;