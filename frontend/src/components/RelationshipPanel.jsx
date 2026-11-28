export default function RelationshipPanel({ relationships }) {
  return (
    <div className="panel-section">
      <div className="section-title">
        RELATIONSHIPS <span>{relationships.length}</span>
      </div>

      {relationships.length === 0 ? (
        <div className="placeholder-card">No relationships detected.</div>
      ) : (
        <div className="relationship-list">
          {relationships.map((relationship, index) => (
            <div className="relationship-item" key={index}>
              <strong>{relationship.source_table}</strong>

              <span>
                {relationship.source_column} <b>→</b>{" "}
                {relationship.target_column}
              </span>

              <small>{relationship.target_table}</small>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
