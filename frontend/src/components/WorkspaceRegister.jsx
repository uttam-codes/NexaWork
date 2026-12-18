import { useState } from "react";
import "../styles/WorkspaceRegister.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const initialForm = {
  workspace_name: "",
  owner_name: "",
  company_name: "",
  company_size: "",
  industry: "",
  owner_email: "",
  password: "",
};

export default function WorkspaceRegister({ onRegistered, onLogin }) {
  const [form, setForm] = useState(initialForm);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  function handleChange(event) {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setMessage("");
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/workspaces`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          ...form,
          company_size: form.company_size || null,
          industry: form.industry || null,
        }),
      });

      const result = await response.json().catch(() => ({}));

      if (!response.ok) {
        if (response.status === 409) {
          throw new Error("That email is already registered. Log in or use a different email.");
        }
        if (response.status >= 500) {
          throw new Error("We couldn't create your workspace right now. Please try again shortly.");
        }
        throw new Error(result.detail || "Please check your details and try again.");
      }

      setForm(initialForm);
      setMessage("Workspace created. Please log in.");
      onRegistered?.();
    } catch (error) {
      if (error instanceof TypeError) {
        setMessage("We can't reach NexaWork right now. Check that the service is running, then try again.");
      } else {
        setMessage(error.message || "Something went wrong. Please try again.");
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="register-page">
      <form className="register-card" onSubmit={handleSubmit}>
        <p className="eyebrow">NexaWork</p>
        <h1>Create your workspace</h1>
        <p className="subtitle">
          Set up your company workspace and owner account.
        </p>

        <label>
          Workspace name
          <input
            name="workspace_name"
            value={form.workspace_name}
            onChange={handleChange}
            placeholder="Acme Workspace"
            required
          />
        </label>

        <label>
          Owner name
          <input
            name="owner_name"
            value={form.owner_name}
            onChange={handleChange}
            placeholder="Amina Rahman"
            required
          />
        </label>

        <label>
          Company name
          <input
            name="company_name"
            value={form.company_name}
            onChange={handleChange}
            placeholder="Acme Ltd"
            required
          />
        </label>

        <div className="form-row">
          <label>
            Company size
            <select
              name="company_size"
              value={form.company_size}
              onChange={handleChange}
            >
              <option value="">Select size</option>
              <option value="1-10">1–10</option>
              <option value="11-50">11–50</option>
              <option value="51-200">51–200</option>
              <option value="201-500">201–500</option>
              <option value="500+">500+</option>
            </select>
          </label>

          <label>
            Industry
            <input
              name="industry"
              value={form.industry}
              onChange={handleChange}
              placeholder="Technology"
            />
          </label>
        </div>

        <label>
          Owner email
          <input
            type="email"
            name="owner_email"
            value={form.owner_email}
            onChange={handleChange}
            placeholder="you@company.com"
            autoComplete="email"
            required
          />
        </label>

        <label>
          Password
          <input
            type="password"
            name="password"
            value={form.password}
            onChange={handleChange}
            placeholder="Create a password"
            autoComplete="new-password"
            minLength={8}
            required
          />
        </label>

        {message && <p className="form-message">{message}</p>}

        <button type="submit" disabled={loading}>
          {loading ? "Creating workspace..." : "Create workspace"}
        </button>

        <p className="form-footer">
          Already have an account?{" "}
          <button
            type="button"
            className="text-button"
            onClick={onLogin}
            >
            Log in
         </button>
        </p>
      </form>
    </main>
  );
}
