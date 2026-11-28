export default function UploadPanel({
  status,
  processingStep,
  error,
  fileInputRef,
  onUploadClick,
  onFilesSelected,
}) {
  const isUploading = status === "uploading";

  return (
    <section className="landing-content">
      <div className="landing-orbit">
        <span className="orbit-dot orbit-dot-one" />
        <span className="orbit-dot orbit-dot-two" />
        <div className="landing-symbol">↯</div>
      </div>

      <p className="eyebrow">CONVERSATIONAL DATA WORKSPACE</p>

      <h1>
        Ask your data.
        <br />
        <span>Get a clear answer.</span>
      </h1>

      <button
        className={`upload-zone ${isUploading ? "is-uploading" : ""}`}
        onClick={onUploadClick}
        disabled={isUploading}
        type="button"
      >
        <span className="upload-icon">{isUploading ? "◌" : "↑"}</span>

        <span>
          <strong>
            {isUploading ? processingStep : "Upload your dataset"}
          </strong>
          <small>CSV or XLSX · multiple files supported</small>
        </span>

        <span className="upload-arrow">↗</span>
      </button>

      <input
        ref={fileInputRef}
        type="file"
        accept=".csv,.xlsx"
        multiple
        hidden
        onChange={onFilesSelected}
      />

      {status === "error" && (
        <div className="error-banner">{error}</div>
      )}
    </section>
  );
}