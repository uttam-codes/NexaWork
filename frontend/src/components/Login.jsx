import { useState } from "react";
import "../styles/Login.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export default function Login({ onLogin, onRegister }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });

      const result = await response.json().catch(() => ({}));

      if (!response.ok) {
        if (response.status === 401) {
          throw new Error("Email or password is incorrect. Please try again.");
        }
        if (response.status >= 500) {
          throw new Error("We couldn't sign you in right now. Please try again shortly.");
        }
        throw new Error(result.detail || "Please check your details and try again.");
      }

      localStorage.setItem("access_token", result.access_token);
      onLogin?.();
    } catch (err) {
      if (err instanceof TypeError) {
        setError("We can't reach NexaWork right now. Check that the service is running, then try again.");
      } else {
        setError(err.message || "Something went wrong. Please try again.");
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="login-page">
      <form className="login-card" onSubmit={handleSubmit}>
        <p className="eyebrow">NexaWork</p>
        <h1>Welcome back</h1>
        <p className="subtitle">Log in to continue to your workspace.</p>

        <label>
          Email
          <input
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            autoComplete="email"
            required
          />
        </label>

        <label>
          Password
          <input
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            autoComplete="current-password"
            required
          />
        </label>

        {error && <p className="form-error">{error}</p>}

        <button type="submit" disabled={loading}>
          {loading ? "Logging in..." : "Log in"}
        </button>

        <p className="form-footer">
          New to NexaWork?{" "}
          <button type="button" className="text-button" onClick={onRegister}>
            Create workspace
          </button>
        </p>
      </form>
    </main>
  );
}
