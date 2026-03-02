import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../api/client";
import { clearToken, setToken, getToken } from "../auth/token";
import { me } from "../api/auth";
import { createTask, deleteTask, listTasks, updateTaskStatus } from "../api/tasks";
import type { Task } from "../types/task";
import type { MeResponse } from "../types/auth";

export default function DashboardPage() {
  const navigate = useNavigate();

  const [meData, setMeData] = useState<MeResponse | null>(null);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [title, setTitle] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  async function bootstrapSessionIfNeeded() {
    const token = getToken();
    if (token) return;

    // ✅ Opción B: intenta levantar access usando refresh cookie HttpOnly
    const res = await api.post("/api/v1/auth/refresh");
    const newAccess = res.data?.access_token;
    if (!newAccess) throw new Error("No access token on refresh");
    setToken(newAccess);
  }

  async function load() {
    setError(null);
    setLoading(true);
    try {
      await bootstrapSessionIfNeeded();

      const [meRes, tasksRes] = await Promise.all([me(), listTasks()]);
      setMeData(meRes);
      setTasks(tasksRes);
    } catch (err: any) {
      const msg =
        err?.response?.data?.error?.message ||
        err?.response?.data?.detail ||
        "Failed to load dashboard";
      setError(msg);

      if (err?.response?.status === 401) {
        clearToken();
        navigate("/", { replace: true });
      }
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function onCreate(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      const trimmed = title.trim();
      if (!trimmed) return;
      const t = await createTask(trimmed);
      setTitle("");
      setTasks((prev) => [t, ...prev]);
    } catch (err: any) {
      const msg =
        err?.response?.data?.error?.message ||
        err?.response?.data?.detail ||
        "Failed to create task";
      setError(msg);
    }
  }

  async function onToggle(task: Task) {
    setError(null);
    try {
      const nextStatus = task.status === "open" ? "closed" : "open";
      const updated = await updateTaskStatus(task.id, nextStatus);
      setTasks((prev) => prev.map((t) => (t.id === task.id ? updated : t)));
    } catch (err: any) {
      const msg =
        err?.response?.data?.error?.message ||
        err?.response?.data?.detail ||
        "Failed to update task";
      setError(msg);
    }
  }

  async function onDelete(task: Task) {
    setError(null);
    try {
      await deleteTask(task.id);
      setTasks((prev) => prev.filter((t) => t.id !== task.id));
    } catch (err: any) {
      const msg =
        err?.response?.data?.error?.message ||
        err?.response?.data?.detail ||
        "Failed to delete task";
      setError(msg);
    }
  }

  async function onLogout() {
    try {
      // ✅ revoca refresh en server + borra cookie
      await api.post("/api/v1/auth/logout");
    } catch {
      // logout idempotente
    } finally {
      clearToken();
      navigate("/", { replace: true });
    }
  }

  if (loading) {
    return <div style={{ maxWidth: 800, margin: "40px auto", padding: 16 }}>Loading...</div>;
  }

  return (
    <div style={{ maxWidth: 800, margin: "40px auto", padding: 16 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12 }}>
        <div>
          <h1 style={{ margin: 0 }}>Dashboard</h1>
          {meData && (
            <p style={{ marginTop: 6 }}>
              Logged as <b>{meData.email}</b> ({meData.role})
            </p>
          )}
        </div>

        <div style={{ display: "flex", gap: 8 }}>
          <button onClick={load} style={{ padding: 10 }}>
            Refresh
          </button>
          <button onClick={onLogout} style={{ padding: 10 }}>
            Logout
          </button>
        </div>
      </div>

      {error && (
        <div style={{ padding: 10, background: "#ffeded", border: "1px solid #ffb3b3", marginTop: 12 }}>
          {error}
        </div>
      )}

      <form onSubmit={onCreate} style={{ display: "flex", gap: 10, marginTop: 16 }}>
        <input
          style={{ flex: 1, padding: 12 }}
          placeholder="New task title..."
          value={title}
          onChange={(e) => setTitle(e.target.value)}
        />
        <button type="submit" disabled={!title.trim()} style={{ padding: 12 }}>
          Add
        </button>
      </form>

      <div style={{ marginTop: 20, display: "grid", gap: 10 }}>
        {tasks.map((t) => (
          <div
            key={t.id}
            style={{
              border: "1px solid #ddd",
              borderRadius: 10,
              padding: 12,
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              gap: 12,
            }}
          >
            <div style={{ flex: 1 }}>
              <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
                <b>{t.title}</b>
                <span
                  style={{
                    padding: "2px 8px",
                    borderRadius: 999,
                    border: "1px solid #ccc",
                    fontSize: 12,
                  }}
                >
                  {t.status}
                </span>
              </div>
              <div style={{ fontSize: 12, opacity: 0.8, marginTop: 6 }}>
                id={t.id}
                {meData?.role === "admin" ? ` · owner_id=${t.owner_id}` : ""}
              </div>
            </div>

            <div style={{ display: "flex", gap: 8 }}>
              <button onClick={() => onToggle(t)} style={{ padding: "10px 12px" }}>
                {t.status === "open" ? "Close" : "Reopen"}
              </button>
              <button onClick={() => onDelete(t)} style={{ padding: "10px 12px" }}>
                Delete
              </button>
            </div>
          </div>
        ))}

        {tasks.length === 0 && (
          <div style={{ padding: 12, border: "1px dashed #aaa", borderRadius: 10, marginTop: 10 }}>
            No tasks yet.
          </div>
        )}
      </div>
    </div>
  );
}
