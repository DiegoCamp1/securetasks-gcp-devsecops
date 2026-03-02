import axios from "axios";
import { getToken, setToken, clearToken } from "../auth/token";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 10000,
  withCredentials: true, // ✅ manda la cookie HttpOnly refresh_token
});

// ---- Request: añade access token si existe ----
api.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers = config.headers ?? {};
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ---- Response: si 401, intenta refresh 1 vez y reintenta ----
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;

    // si no hay respuesta o no es 401 -> normal
    if (!error.response || error.response.status !== 401) {
      return Promise.reject(error);
    }

    // evita loop infinito
    if (original?._retry) {
      return Promise.reject(error);
    }
    original._retry = true;

    try {
      // refresh usa cookie HttpOnly (no mandamos refresh en body)
      const res = await api.post("/api/v1/auth/refresh");
      const newAccess = res.data?.access_token;

      if (!newAccess) {
        throw new Error("No access token from refresh");
      }

      setToken(newAccess);

      // reintenta request original con el nuevo access
      original.headers = original.headers ?? {};
      original.headers.Authorization = `Bearer ${newAccess}`;
      return api(original);
    } catch (e) {
      // refresh falló: limpiar y forzar login
      clearToken();
      return Promise.reject(e);
    }
  }
);

export default api;
