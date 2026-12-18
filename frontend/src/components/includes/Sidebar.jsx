import "../../styles/Sidebar.css";

const menuItems = [
  { label: "Overview", icon: "⌂" },
  { label: "Projects", icon: "▦" },
];

export default function Sidebar({ activeMenu, onSelect }) {
  return (
    <aside className="app-sidebar">
      <p className="sidebar-heading">WORKSPACE</p>

      <nav className="sidebar-menu" aria-label="Workspace menu">
        {menuItems.map((item) => (
          <button
            key={item.label}
            type="button"
            className={`sidebar-menu-item ${
              activeMenu === item.label ? "active" : ""
            }`}
            onClick={() => onSelect(item.label)}
          >
            <span className="sidebar-menu-icon" aria-hidden="true">
              {item.icon}
            </span>
            <span>{item.label}</span>
          </button>
        ))}
      </nav>
    </aside>
  );
}