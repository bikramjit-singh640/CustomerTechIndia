const JSON_HEADERS = { "Content-Type": "application/json" };

async function request(url, options = {}) {
  const res = await fetch(url, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const msg = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail || "Request failed");
    throw new Error(msg);
  }
  return data;
}

export const apiClient = {
  getHealth: () => request("/health"),
  getAnalytics: () => request("/api/analytics"),
  getCohorts: () => request("/api/cohorts"),
  getCustomers: (params) => request(`/api/customers?${new URLSearchParams(params).toString()}`),
  getCustomerDetail: (customerId) => request(`/api/customers/${encodeURIComponent(customerId)}`),
  predictSingle: (payload) =>
    request("/api/predict", { method: "POST", headers: JSON_HEADERS, body: JSON.stringify(payload) }),
  predictBatchJson: (records) =>
    request("/api/predict-batch", { method: "POST", headers: JSON_HEADERS, body: JSON.stringify({ records }) }),
  predictBatchCsv: (file) => {
    const formData = new FormData();
    formData.append("file", file);
    return request("/api/predict-batch-csv", { method: "POST", body: formData });
  },
  getPredictions: (limit = 15) => request(`/api/predictions?limit=${limit}`),
  getCampaigns: (status = "") =>
    request(status ? `/api/campaigns?status=${encodeURIComponent(status)}` : "/api/campaigns"),
  createCampaign: (payload) =>
    request("/api/campaigns", { method: "POST", headers: JSON_HEADERS, body: JSON.stringify(payload) }),
  updateCampaignStatus: (id, status) =>
    request(`/api/campaigns/${id}`, { method: "PATCH", headers: JSON_HEADERS, body: JSON.stringify({ status }) }),
  getOpsStatus: () => request("/api/ops-status"),
};
