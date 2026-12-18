import { useEffect, useState } from "react";
import "../styles/Dashboard.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export default function Dashboard({ onLogout }) {
  const [workspace, setWorkspace] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadWorkspace() {
      const token = localStorage.getItem("access_token");

      if (!token) {
        onLogout?.();
        return;
      }

      try {
        const response = await fetch(`${API_URL}/my-workspace`, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        const result = await response.json().catch(() => ({}));

        if (response.status === 401) {
          localStorage.removeItem("access_token");
          onLogout?.();
          return;
        }

        if (!response.ok) {
          throw new Error(result.detail || "Couldn't load your workspace.");
        }

        setWorkspace(result);
      } catch (requestError) {
        setError(
          requestError instanceof TypeError
            ? "We can't reach NexaWork right now. Please try again."
            : requestError.message
        );
      } finally {
        setLoading(false);
      }
    }

    loadWorkspace();
  }, [onLogout]);

  return (
    <main className="dashboard-page">
      <header className="dashboard-header">
        <span className="dashboard-brand">NexaWork</span>
        <button className="dashboard-logout" onClick={onLogout}>
          Log out
        </button>
      </header>

      <section className="dashboard-content">
        <p className="dashboard-kicker">Workspace overview</p>

        {loading && <p>Opening your workspace…</p>}

        {error && (
          <p className="dashboard-error" role="alert">
            {error}
          </p>
        )}

        {workspace && (
          <>
            <h1>Welcome, {workspace.owner_name}</h1>
            <p className="dashboard-intro">Your workspace is ready.</p>

            <article className="workspace-summary">
              <div>
                <p className="summary-label">Workspace</p>
                <h2>{workspace.workspace_name}</h2>
                <p>{workspace.company_name}</p>
              </div>
              <span className="workspace-status">Active</span>
            </article>

            <div className="dashboard-info">
              <p>
                <span>Owner email</span>
                <strong>{workspace.owner_email}</strong>
              </p>
              <p>
                <span>Company size</span>
                <strong>{workspace.company_size || "Not specified"}</strong>
              </p>
              <p>
                <span>Industry</span>
                <strong>{workspace.industry || "Not specified"}</strong>
              </p>
            </div>
          </>
        )}
      </section>
    </main>
  );
}