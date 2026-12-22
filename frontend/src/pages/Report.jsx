function Report() {
  return (
    <div className="page">
      <h1>Bill Analysis Report</h1>
      <p>Review the potential discrepancies found in your bill.</p>

      <div className="summary">
        <h3>Calculation Differences</h3>
        <p>₹0.00</p>

        <h3>Worth Reviewing</h3>
        <p>₹0.00</p>
      </div>

      <p>No report generated yet. Confirm your bill first.</p>

      <button>Update Report</button>
    </div>
  );
}

export default Report;