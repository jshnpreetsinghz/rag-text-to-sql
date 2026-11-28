const API_BASE_URL = "http://127.0.0.1:8000/api";

async function handleResponse(response, fallbackMessage) {
  if (!response.ok) {
    const errorText = await response.text();

    let message = errorText || fallbackMessage;

    try {
      const parsed = JSON.parse(errorText);
      message = parsed.detail || fallbackMessage;
    } catch {
      // Keep original error text
    }

    throw new Error(message);
  }

  return response.json();
}

export async function uploadDatasets(files, datasetId = null) {
  const formData = new FormData();

  files.forEach((file) => {
    formData.append("files", file);
  });

  if (datasetId) {
    formData.append("dataset_id", String(datasetId));
  }

  const response = await fetch(
    `${API_BASE_URL}/datasets/upload`,
    {
      method: "POST",
      body: formData,
    }
  );

  return handleResponse(
    response,
    "Dataset upload failed."
  );
}

export async function getDatasetSchema(datasetId) {
  const response = await fetch(
    `${API_BASE_URL}/datasets/${datasetId}/schema`
  );

  return handleResponse(
    response,
    "Failed to load dataset schema."
  );
}

export async function startQuery(
  datasetId,
  question,
  conversationId
) {
  const response = await fetch(
    `${API_BASE_URL}/query`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        question,
        conversation_id: conversationId,
      }),
    }
  );

  const result = await handleResponse(
    response,
    "Query failed."
  );

  return {
    ...result,

    needs_clarification:
      result.status === "clarification_required",

    clarification:
      result.clarification_question || "",

    final_answer:
      result.answer || "",

    validated_sql:
      result.sql || "",

    query_result:
      result.result || [],
  };
}

export async function continueQuery(
  datasetId,
  conversationId,
  clarification
) {
  const response = await fetch(
    `${API_BASE_URL}/query/continue`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        conversation_id: conversationId,
        clarification_answer: clarification,
      }),
    }
  );

  const result = await handleResponse(
    response,
    "Query continuation failed."
  );

  return {
    ...result,

    needs_clarification:
      result.status === "clarification_required",

    clarification:
      result.clarification_question || "",

    final_answer:
      result.answer || "",

    validated_sql:
      result.sql || "",

    query_result:
      result.result || [],
  };
}