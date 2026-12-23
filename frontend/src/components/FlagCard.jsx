function FlagCard({
  title,
  description,
  amount,
  checked = false,
  onChange,
  disabled = false,
}) {
  return (
    <div className="summary">
      <h3>{title}</h3>

      <p>{description}</p>

      {amount !== undefined && amount !== null && (
        <strong>{amount}</strong>
      )}

      <label
        style={{
          display: "flex",
          alignItems: "center",
          gap: "10px",
          marginTop: "16px",
        }}
      >
        <input
          type="checkbox"
          checked={checked}
          onChange={(event) => onChange?.(event.target.checked)}
          disabled={disabled}
          style={{ width: "auto", margin: 0 }}
        />

        Include in letter
      </label>
    </div>
  );
}

export default FlagCard;