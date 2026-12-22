function Letter() {
  return (
    <div className="page">
      <h1>Request for Bill Clarification</h1>

      <label>Patient Name</label>
      <input type="text" placeholder="Enter patient name" />

      <label>Bill Number</label>
      <input type="text" placeholder="Enter bill number" />

      <label>Bill Date</label>
      <input type="date" />

      <h3>Letter Preview</h3>
      <p>
        Dear Hospital Team,
        <br /><br />
        I request clarification regarding certain items
        in my hospital bill.
      </p>

      <button onClick={() => window.print()}>
        Save as PDF
      </button>
    </div>
  );
}

export default Letter;