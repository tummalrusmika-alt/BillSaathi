function FlagCard({ title, description, amount }) {
  return (
    <div className="summary">
      <h3>{title}</h3>
      <p>{description}</p>
      <strong>{amount}</strong>

      <label>
        <input type="checkbox" />
        Include in letter
      </label>
    </div>
  );
}

export default FlagCard;