export default function ClarificationPanel({
  queryResult,
  clarification,
  queryLoading,
  onClarificationChange,
  onSubmit,
}) {
  return (
    <section className="clarification-search reveal">
      <div className="clarification-search-icon">?</div>

      <div className="clarification-search-content">
        <span>CLARIFICATION NEEDED</span>

        <p>
          {queryResult?.clarification ||
            queryResult?.clarification_question}
        </p>

        <input
          value={clarification}
          onChange={(event) => onClarificationChange(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter") {
              event.preventDefault();
              onSubmit();
            }
          }}
          placeholder="Type your clarification..."
        />
      </div>

      <button
        className="clarification-ask-button"
        type="button"
        disabled={!clarification.trim() || queryLoading}
        onClick={onSubmit}
        aria-label="Send clarification"
      >
        {queryLoading ? "•••" : "↗"}
      </button>
    </section>
  );
}
