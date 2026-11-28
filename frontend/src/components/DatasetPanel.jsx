import SchemaPanel from "./SchemaPanel";
import RelationshipPanel from "./RelationshipPanel";

export default function DatasetPanel({ dataset, tables, relationships, onClose }) {
  const datasetName =
    dataset?.dataset_name ||
    dataset?.dataset?.dataset_name ||
    "Uploaded dataset";

  return (
    <aside className="data-panel open">
      <div className="panel-header">
        <div>
          <span className="panel-label">DATA CONTEXT</span>
          <h2>Dataset</h2>
        </div>

        <button
          className="panel-close"
          onClick={onClose}
          aria-label="Close dataset panel"
          type="button"
        >
          ‹
        </button>
      </div>

      <div className="panel-section">
        <div className="section-title">SOURCE</div>

        <div className="file-item">
          <span className="file-icon">▦</span>

          <div>
            <strong>{datasetName}</strong>
            <small>
              {dataset?.table_count || tables.length} table(s) · ready
            </small>
          </div>
        </div>
      </div>

      <SchemaPanel tables={tables} />
      <RelationshipPanel relationships={relationships} />
    </aside>
  );
}
