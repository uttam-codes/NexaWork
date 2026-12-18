import "../../styles/Header.css";

export default function Header({ workspaceName, onLogout }) {
  return (
    <header className="app-header">
      <a className="app-header-brand" href="#overview">
        <span className="brand-mark" aria-hidden="true" />
        NexaWork
      </a>

      <div className="app-header-right">
        <span className="app-header-workspace">
          {workspaceName || "My workspace"}
        </span>
        <button className="app-header-logout" type="button" onClick={onLogout}>
          Log out
        </button>
      </div>
    </header>
  );
}