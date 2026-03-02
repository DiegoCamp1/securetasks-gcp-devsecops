import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { register } from "../api/auth";
import { setToken } from "../auth/token";

export default function RegisterPage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("User12345!");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const data = await register(email, password);
      setToken(data.access_token);
      navigate("/dashboard");
    } catch (err: any) {
      const msg =
        err?.response?.data?.error?.message ||
        err?.response?.data?.detail ||
        "Register failed";
      setError(msg);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ maxWidth: 420, margin: "80px auto", padding: 16 }}>
      <h1>SecureTasks</h1>
      <p>Create account</p>

      <form onSubmit={onSubmit} style={{ display: "grid", gap: 12 }}>
        <label>
          Email
          <input
            style={{ width: "100%", padding: 10, marginTop: 6 }}
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            autoComplete="username"
          />
        </label>

        <label>
          Password
          <input
            style={{ width: "100%", padding: 10, marginTop: 6 }}
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete="new-password"
          />
        </label>

        {error && (
          <div style={{ padding: 10, background: "#ffeded", border: "1px solid #ffb3b3" }}>
            {error}
          </div>
        )}

        <button type="submit" disabled={loading || !email} style={{ padding: 12 }}>
          {loading ? "Creating..." : "Create account"}
        </button>

        <button type="button" onClick={() => navigate("/")} style={{ padding: 12 }}>
          Back to login
        </button>
      </form>
    </div>
  );
}
