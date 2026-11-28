export default function SchemaPanel({ tables }) {
  return (
    <div className="panel-section">
      <div className="section-title">SCHEMA</div>

      {tables.length === 0 ? (
        <div className="placeholder-card">Schema unavailable.</div>
      ) : (
        <div className="schema-list">
          {tables.map((table, index) => {
            const tableName =
              table?.table_name || table?.name || `Table ${index + 1}`;
            const columns = table?.columns || [];

            return (
              <details
                className="schema-table"
                key={`${tableName}-${index}`}
              >
                <summary>
                  <span>▤</span>
                  {tableName}
                  <em>{columns.length}</em>
                </summary>

                <div className="column-list">
                  {columns.map((column, columnIndex) => (
                    <div
                      className="column-item"
                      key={`${column?.column_name || column?.name}-${columnIndex}`}
                    >
                      <span>•</span>

                      <div>
                        <strong>
                          {column?.column_name || column?.name || "column"}
                        </strong>
                        <small>
                          {column?.data_type || column?.type || ""}
                        </small>
                      </div>
                    </div>
                  ))}
                </div>
              </details>
            );
          })}
        </div>
      )}
    </div>
  );
}
