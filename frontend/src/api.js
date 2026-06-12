import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000",
  headers: { "Content-Type": "application/json" },
});

export const getSchemes      = (page = 1, limit = 20)  => api.get(`/schemes?page=${page}&limit=${limit}`);
export const getSchemeById   = (id)                     => api.get(`/scheme/${id}`);
export const postRecommend   = (profile)                => api.post("/recommend", profile);
export const postChat        = (payload)                => api.post("/chat", payload);
export const getReminders    = ()                       => api.get("/reminders");

export const searchSchemes = async (query) => {
  // Try exact ID match first, then fall back to name search across all schemes
  try {
    const r = await api.get(`/scheme/${encodeURIComponent(query.toUpperCase())}`);
    return [r.data];
  } catch {}
  const r = await api.get(`/schemes?page=1&limit=500`);
  const q = query.toLowerCase();
  return r.data.schemes.filter((s) =>
    s.scheme_name.toLowerCase().includes(q) ||
    s.scheme_id?.toLowerCase().includes(q)
  ).slice(0, 10);
};

export default api;
