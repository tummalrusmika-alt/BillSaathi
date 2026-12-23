function SummaryCard({ title, value }) {
  return (
    <div className="summary">
      <h3>{title}</h3>

      <h2>{value ?? "—"}</h2>
    </div>
  );
}

export default SummaryCard;