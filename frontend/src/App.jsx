import { useEffect, useRef, useState } from "react";
import {
  uploadDatasets,
  getDatasetSchema,
  startQuery,
  continueQuery,
} from "./services/api";
import "./styles/theme.css";

import UploadPanel from "./components/UploadPanel";
import DatasetPanel from "./components/DatasetPanel";
import QueryPanel from "./components/QueryPanel";
import ClarificationPanel from "./components/ClarificationPanel";
import ResultPanel from "./components/ResultPanel";

function getDatasetId(dataset) {
  return dataset?.dataset_id || dataset?.dataset?.dataset_id || dataset?.id;
}

function getConversationId(dataset) {
  return dataset?.conversation_id || dataset?.conversation?.conversation_id;
}

const STORAGE_KEY = "data-query-studio-session";

function loadSavedSession() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    return saved ? JSON.parse(saved) : null;
  } catch {
    return null;
  }
}

function App() {
  const fileInputRef = useRef(null);
  const resultRef = useRef(null);

  const savedSession = loadSavedSession();

  const [status, setStatus] = useState(
    savedSession?.dataset ? "ready" : "idle"
  );
  const [processingStep, setProcessingStep] = useState("");
  const [error, setError] = useState("");
  const [dataset, setDataset] = useState(savedSession?.dataset || null);
  const [schema, setSchema] = useState(savedSession?.schema || null);
  const [panelOpen, setPanelOpen] = useState(false);

  const [question, setQuestion] = useState(savedSession?.question || "");
  const [clarification, setClarification] = useState(
    savedSession?.clarification || ""
  );
  const [queryLoading, setQueryLoading] = useState(false);
  const [queryResult, setQueryResult] = useState(
    savedSession?.queryResult || null
  );
  const [infoOpen, setInfoOpen] = useState(false);

  const isReady = status === "ready";

  // Persist session
  useEffect(() => {
    if (!dataset) return;
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({ dataset, schema, question, clarification, queryResult })
    );
  }, [dataset, schema, question, clarification, queryResult]);

  const handleFiles = async (event) => {
    const files = Array.from(event.target.files || []);
    if (!files.length) return;

    const existingDatasetId = getDatasetId(dataset);

    setError("");
    setStatus("uploading");
    setProcessingStep("Uploading dataset");
    setSchema(null);
    setQueryResult(null);
    setQuestion("");
    setClarification("");

    try {
      setProcessingStep("Ingesting dataset");
      const result = await uploadDatasets(files, existingDatasetId);
      setDataset(result);

      const datasetId = getDatasetId(result);
      if (datasetId) {
        setProcessingStep("Discovering schema");
        const schemaResult = await getDatasetSchema(datasetId);
        setSchema(schemaResult);
      }

      setProcessingStep("Ready");
      setStatus("ready");
    } catch (err) {
      console.error(err);
      setError(err.message || "Dataset upload failed.");
      setStatus("error");
    }

    event.target.value = "";
  };

  const handleUploadClick = () => {
    if (!queryLoading && status !== "uploading") {
      fileInputRef.current?.click();
    }
  };

  const handleNewChat = () => {
    localStorage.removeItem(STORAGE_KEY);
    setStatus("idle");
    setProcessingStep("");
    setError("");
    setDataset(null);
    setSchema(null);
    setQuestion("");
    setClarification("");
    setQueryLoading(false);
    setQueryResult(null);
    setPanelOpen(false);
    setInfoOpen(false);
    if (fileInputRef.current) fileInputRef.current.value = "";
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const applyResult = (result) => {
    setQueryResult(result);
    setClarification("");
  };

  const handleQuery = async () => {
    const text = question.trim();
    if (!text || queryLoading || !isReady) return;

    setError("");
    setQueryResult(null);
    setClarification("");
    setQueryLoading(true);
    setProcessingStep("Understanding question");

    try {
      const datasetId = getDatasetId(dataset);
      const conversationId = getConversationId(dataset);

      setProcessingStep("Retrieving relevant schema");
      const result = await startQuery(datasetId, text, conversationId);
      applyResult(result);
    } catch (err) {
      console.error(err);
      setError(err.message || "Query failed.");
    } finally {
      setQueryLoading(false);
      setProcessingStep("");
    }
  };

  const handleClarification = async (value = clarification) => {
    const text = value.trim();
    if (!text || queryLoading) return;

    setError("");
    setQueryLoading(true);
    setProcessingStep("Resolving clarification");

    try {
      const datasetId = getDatasetId(dataset);
      const conversationId = getConversationId(dataset);
      const result = await continueQuery(datasetId, conversationId, text);
      applyResult(result);
    } catch (err) {
      console.error(err);
      setError(err.message || "Query continuation failed.");
    } finally {
      setQueryLoading(false);
      setProcessingStep("");
    }
  };

  // Scroll to result when it arrives
  useEffect(() => {
    if (queryResult && resultRef.current) {
      const timer = window.setTimeout(() => {
        resultRef.current.scrollIntoView({ behavior: "smooth", block: "start" });
      }, 120);
      return () => window.clearTimeout(timer);
    }
  }, [queryResult]);

  const tables =
    schema?.tables || schema?.schema?.tables || [];
  const relationships =
    schema?.relationships || schema?.schema?.relationships || [];

  const finalAnswer =
    queryResult?.final_answer || queryResult?.answer || "";
  const generatedSql =
    queryResult?.validated_sql || queryResult?.generated_sql || queryResult?.sql || "";
  const rows =
    queryResult?.query_result || queryResult?.result || [];
  const needsClarification =
    queryResult?.needs_clarification ||
    queryResult?.status === "clarification_required" ||
    Boolean(queryResult?.clarification);

  // ── Landing / Upload screen ──────────────────────────────────────────────────
  if (!isReady) {
    return (
      <main className="app landing-shell">
        <header className="landing-header">
          <div className="brand">
            <div className="brand-mark">⌁</div>
            <span>Data Query Studio</span>
          </div>
          <span className="product-badge">RAG · TEXT-TO-SQL</span>
        </header>

        <UploadPanel
          status={status}
          processingStep={processingStep}
          error={error}
          fileInputRef={fileInputRef}
          onUploadClick={handleUploadClick}
          onFilesSelected={handleFiles}
        />

        <footer className="landing-footer">
          <span>Schema-aware</span>
          <i />
          <span>RAG-powered</span>
          <i />
          <span>Conversational clarification</span>
        </footer>
      </main>
    );
  }

  // ── Workspace screen ─────────────────────────────────────────────────────────
  return (
    <main className="app">
      <div className={`workbench ${panelOpen ? "panel-is-open" : ""}`}>

        {/* Dataset side panel */}
        {panelOpen && (
          <DatasetPanel
            dataset={dataset}
            tables={tables}
            relationships={relationships}
            onClose={() => setPanelOpen(false)}
          />
        )}

        {!panelOpen && (
          <button
            className="edge-toggle"
            type="button"
            onClick={() => setPanelOpen(true)}
            aria-label="Open dataset panel"
          >
            ›
          </button>
        )}

        {/* Main workspace */}
        <section className="main-workspace">
          <header className="workspace-header">
            <div className="brand compact">
              <div className="brand-mark">⌁</div>
              <span>Data Query Studio</span>
            </div>

            <div className="dataset-status">
              <span className="status-dot" />
              <span>Dataset ready</span>
            </div>
          </header>

          <div className="workspace-content">
            <div className="query-header-row">
              <div>
                <span className="workspace-kicker">QUERY WORKSPACE</span>
                <h1>Explore your data</h1>
              </div>

              <div className="workspace-actions">
                <button
                  className="see-dataset"
                  type="button"
                  onClick={() => setPanelOpen(true)}
                >
                  See dataset
                </button>

                <button
                  className="new-chat-button"
                  type="button"
                  onClick={handleNewChat}
                >
                  ＋ New Chat
                </button>

                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".csv,.xlsx"
                  multiple
                  hidden
                  onChange={handleFiles}
                />
              </div>
            </div>

            <QueryPanel
              question={question}
              queryLoading={queryLoading}
              processingStep={processingStep}
              infoOpen={infoOpen}
              onQuestionChange={setQuestion}
              onAsk={handleQuery}
              onToggleInfo={() => setInfoOpen((v) => !v)}
            />

            {error && (
              <div className="error-banner work-error">{error}</div>
            )}

            {needsClarification && !queryLoading && (
              <ClarificationPanel
                queryResult={queryResult}
                clarification={clarification}
                queryLoading={queryLoading}
                onClarificationChange={setClarification}
                onSubmit={() => handleClarification()}
              />
            )}

            {queryResult && !needsClarification && !queryLoading && (
              <ResultPanel
                finalAnswer={finalAnswer}
                rows={rows}
                generatedSql={generatedSql}
                resultRef={resultRef}
              />
            )}
          </div>
        </section>
      </div>
    </main>
  );
}

export default App;
