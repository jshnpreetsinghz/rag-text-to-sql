export default function QueryPanel({
  question,
  queryLoading,
  processingStep,
  infoOpen,
  onQuestionChange,
  onAsk,
  onToggleInfo,
}) {
  return (
    <div className="query-box-wrap">
      <div className="query-box">
        <span className="query-glyph">⌕</span>

        <textarea
          value={question}
          placeholder="Ask anything about your data..."
          rows={2}
          onChange={(event) => onQuestionChange(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter" && !event.shiftKey) {
              event.preventDefault();
              onAsk();
            }
          }}
        />

        <div className="query-actions">
          <div className="info-wrap">
            <button
              className={`info-button ${infoOpen ? "active" : ""}`}
              type="button"
              aria-label="About this query workspace"
              onClick={onToggleInfo}
            >
              ⓘ
            </button>

            {infoOpen && (
              <div className="info-popover">
                <strong>How it works</strong>

                <p>
                  Your natural-language question is matched against the dataset
                  schema and relevant RAG context before SQL is generated and
                  validated.
                </p>

                <div className="info-tags">
                  <span>Schema-aware</span>
                  <span>RAG</span>
                  <span>SQL validation</span>
                </div>
              </div>
            )}
          </div>

          <button
            className="ask-button"
            type="button"
            disabled={!question.trim() || queryLoading}
            onClick={onAsk}
            aria-label="Ask question"
          >
            {queryLoading ? "◌" : "↗"}
          </button>
        </div>
      </div>

      <div className="query-hint">
        <span>Enter to ask</span>
        <span>Shift + Enter for a new line</span>
      </div>

      {queryLoading && (
        <div className="processing-card">
          <div className="processing-spinner">✦</div>

          <div>
            <strong>{processingStep || "Working on your query"}</strong>
            <small>Using schema context, retrieval and SQL reasoning</small>
          </div>

          <div className="processing-dots">
            <i />
            <i />
            <i />
          </div>
        </div>
      )}
    </div>
  );
}
