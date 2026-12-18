import { useEffect, useState } from "react";
import "../styles/Projects.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export default function Projects() {
  const [projects, setProjects] = useState([]);
  const [formOpen, setFormOpen] = useState(false);
  const [editingProject, setEditingProject] = useState(null);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  async function loadProjects() {
    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(`${API_URL}/my-workspace/projects`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      const result = await response.json().catch(() => []);

      if (!response.ok) {
        throw new Error(result.detail || "Couldn't load projects.");
      }

      setProjects(result);
      setError("");
    } catch (requestError) {
      setError(
        requestError instanceof TypeError
          ? "We can't reach NexaWork right now."
          : requestError.message
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadProjects();
  }, []);

  function openCreateForm() {
    setEditingProject(null);
    setName("");
    setDescription("");
    setError("");
    setFormOpen(true);
  }

  function openEditForm(project) {
    setEditingProject(project);
    setName(project.name);
    setDescription(project.description || "");
    setError("");
    setFormOpen(true);
  }

  function closeForm() {
    if (saving) return;
    setFormOpen(false);
    setEditingProject(null);
    setName("");
    setDescription("");
    setError("");
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setSaving(true);

    const token = localStorage.getItem("access_token");
    const isEditing = Boolean(editingProject);

    try {
      const url = isEditing
        ? `${API_URL}/my-workspace/projects/${editingProject.id}`
        : `${API_URL}/my-workspace/projects`;

      const response = await fetch(url, {
        method: isEditing ? "PATCH" : "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          name,
          description: description || null,
        }),
      });

      const result = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(result.detail || "Couldn't save the project.");
      }

      if (isEditing) {
        setProjects((current) =>
          current.map((project) =>
            project.id === editingProject.id ? result : project
          )
        );
      } else {
        setProjects((current) => [result, ...current]);
      }

      closeForm();
    } catch (requestError) {
      setError(
        requestError instanceof TypeError
          ? "We can't reach NexaWork right now."
          : requestError.message
      );
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete(project) {
    if (!window.confirm(`Delete "${project.name}"? This can't be undone.`)) {
      return;
    }

    setError("");

    try {
      const token = localStorage.getItem("access_token");
      const response = await fetch(
        `${API_URL}/my-workspace/projects/${project.id}`,
        {
          method: "DELETE",
          headers: { Authorization: `Bearer ${token}` },
        }
      );

      const result = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(result.detail || "Couldn't delete the project.");
      }

      setProjects((current) =>
        current.filter((item) => item.id !== project.id)
      );
    } catch (requestError) {
      setError(
        requestError instanceof TypeError
          ? "We can't reach NexaWork right now."
          : requestError.message
      );
    }
  }

  return (
    <section className="projects-section">
      <div className="projects-heading">
        <div>
          <p className="projects-kicker">Workspace tools</p>
          <h2>Projects</h2>
          <p className="projects-subtitle">
            Organize and manage work for your team.
          </p>
        </div>

        <button className="add-project-button" onClick={openCreateForm}>
          <span aria-hidden="true">+</span> Add project
        </button>
      </div>

      {error && <p className="projects-error" role="alert">{error}</p>}

      {loading ? (
        <p className="projects-empty">Loading projects…</p>
      ) : projects.length === 0 ? (
        <div className="projects-empty-card">
          <div className="empty-project-icon" aria-hidden="true">▦</div>
          <h3>No projects yet</h3>
          <p>Create your first project to get started.</p>
          <button className="add-project-button" onClick={openCreateForm}>
            <span aria-hidden="true">+</span> Add your first project
          </button>
        </div>
      ) : (
        <div className="project-grid">
          {projects.map((project) => (
            <article className="project-card" key={project.id}>
              <div className="project-card-top">
                <div className="project-card-mark" aria-hidden="true">P</div>
                <span className="project-status">Active</span>
              </div>

              <h3>{project.name}</h3>
              <p className="project-description">
                {project.description || "No description added yet."}
              </p>

              <div className="project-card-bottom">
                <time>
                  {project.created_at
                    ? new Date(project.created_at).toLocaleDateString()
                    : ""}
                </time>

                <div className="project-actions">
                  <button type="button" onClick={() => openEditForm(project)}>
                    Edit
                  </button>
                  <button
                    type="button"
                    className="project-delete-button"
                    onClick={() => handleDelete(project)}
                  >
                    Delete
                  </button>
                </div>
              </div>
            </article>
          ))}
        </div>
      )}

      {formOpen && (
        <div className="project-modal-backdrop" onMouseDown={closeForm}>
          <section
            className="project-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="project-modal-title"
            onMouseDown={(event) => event.stopPropagation()}
          >
            <button
              className="project-modal-close"
              type="button"
              onClick={closeForm}
              aria-label="Close"
            >
              ×
            </button>

            <p className="projects-kicker">
              {editingProject ? "Update details" : "New project"}
            </p>
            <h2 id="project-modal-title">
              {editingProject ? "Edit project" : "Create a project"}
            </h2>
            <p className="project-modal-intro">
              Add a clear name and an optional description.
            </p>

            <form className="project-form" onSubmit={handleSubmit}>
              <label>
                Project name
                <input
                  value={name}
                  onChange={(event) => setName(event.target.value)}
                  placeholder="Website redesign"
                  required
                  autoFocus
                />
              </label>

              <label>
                Description <span className="optional-label">Optional</span>
                <textarea
                  value={description}
                  onChange={(event) => setDescription(event.target.value)}
                  placeholder="What is this project about?"
                  rows={4}
                />
              </label>

              {error && <p className="projects-error" role="alert">{error}</p>}

              <div className="project-modal-actions">
                <button
                  className="project-cancel-button"
                  type="button"
                  onClick={closeForm}
                  disabled={saving}
                >
                  Cancel
                </button>
                <button type="submit" disabled={saving}>
                  {saving
                    ? "Saving..."
                    : editingProject
                      ? "Save changes"
                      : "Create project"}
                </button>
              </div>
            </form>
          </section>
        </div>
      )}
    </section>
  );
}