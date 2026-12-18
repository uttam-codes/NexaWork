import { useEffect, useState } from "react";
import Header from "./includes/Header";
import Sidebar from "./includes/Sidebar";
import Projects from "./Projects";
import "../styles/Dashboard.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export default function Dashboard({ onLogout }) {
  const [workspace, setWorkspace] = useState(null);
  const [activeMenu, setActiveMenu] = useState("Overview");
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
          headers: { Authorization: `Bearer ${token}` },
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
    <div className="dashboard-layout">
      <Header
        workspaceName={workspace?.workspace_name}
        onLogout={onLogout}
      />

      <Sidebar activeMenu={activeMenu} onSelect={setActiveMenu} />

      <main className="dashboard-main">
        <div className="dashboard-content">
          {loading && <p className="dashboard-status">Opening your workspace…</p>}

          {error && (
            <p className="dashboard-error" role="alert">
              {error}
            </p>
          )}

          {!loading && !error && activeMenu === "Overview" && workspace && (
            <>
              <p className="dashboard-kicker">Workspace overview</p>
              <h1>Welcome, {workspace.owner_name}</h1>
              <p className="dashboard-intro">
                Here’s what’s happening in your workspace.
              </p>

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

          {!loading && !error && activeMenu === "Projects" && <Projects />}
        </div>
      </main>
    </div>
  );
}