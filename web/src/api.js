const BASE_URL =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, "") ||
  "http://127.0.0.1:8000";

const withAuth = (token) => ({
  Authorization: `Token ${token}`
});

export async function uploadCsv(file, token) {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${BASE_URL}/api/upload/`, {
    method: "POST",
    headers: withAuth(token),
    body: form
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.detail || "Upload failed");
  }
  return res.json();
}

export async function getLatestSummary(token) {
  const res = await fetch(`${BASE_URL}/api/summary/latest/`, {
    headers: withAuth(token)
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.detail || "No datasets found");
  }
  return res.json();
}

export async function getHistory(token) {
  const res = await fetch(`${BASE_URL}/api/summary/history/`, {
    headers: withAuth(token)
  });
  if (!res.ok) {
    throw new Error("Failed to load history");
  }
  return res.json();
}

export async function getEquipment(datasetId, token) {
  const res = await fetch(`${BASE_URL}/api/equipment/${datasetId}/`, {
    headers: withAuth(token)
  });
  if (!res.ok) {
    throw new Error("Failed to load equipment list");
  }
  return res.json();
}

export function getReportUrl(datasetId) {
  return `${BASE_URL}/api/report/${datasetId}/`;
}
