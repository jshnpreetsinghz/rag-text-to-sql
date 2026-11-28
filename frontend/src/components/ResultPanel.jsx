export default function ResultPanel({ finalAnswer, rows, generatedSql, resultRef }) {
  return (
    <section className="result-area" ref={resultRef}>
      <div className="answer-card reveal">
        <div className="result-label">
          <span className="answer-dot" />
          ANSWER
        </div>

        <p>{finalAnswer || "Query completed successfully."}</p>
      </div>

      {rows.length > 0 && (
        <div className="result-card reveal reveal-delay-one">
          <div className="result-card-header">
            <div>
              <span className="result-label">QUERY RESULTS</span>
              <h2>
                {rows.length} {rows.length === 1 ? "row" : "rows"} returned
              </h2>
            </div>

            <span className="result-check">✓ Validated</span>
          </div>

          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  {Object.keys(rows[0] || {}).map((key) => (
                    <th key={key}>{key}</th>
                  ))}
                </tr>
              </thead>

              <tbody>
                {rows.map((row, rowIndex) => (
                  <tr key={rowIndex}>
                    {Object.keys(rows[0] || {}).map((key) => (
                      <td key={`${rowIndex}-${key}`}>
                        {String(row?.[key] ?? "—")}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {generatedSql && (
        <details className="sql-card reveal reveal-delay-two">
          <summary>
            <span>
              <span className="sql-icon">&lt;/&gt;</span> Generated SQL
            </span>
            <b>⌄</b>
          </summary>

          <pre>{generatedSql}</pre>
        </details>
      )}
    </section>
  );
}
