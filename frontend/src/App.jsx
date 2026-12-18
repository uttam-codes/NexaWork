import { useState } from "react";
import WorkspaceRegister from "./components/WorkspaceRegister";
import Login from "./components/Login";
import Dashboard from "./components/Dashboard";

export default function App() {
  const [page, setPage] = useState(
    localStorage.getItem("access_token") ? "dashboard" : "login"
  );

  if (page === "login") {
    return (
      <Login
        onLogin={() => setPage("dashboard")}
        onRegister={() => setPage("register")}
      />
    );
  }

  if (page === "dashboard") {
  return (
    <Dashboard
      onLogout={() => {
        localStorage.removeItem("access_token");
        setPage("login");
      }}
    />
  );
}

  return (
    <WorkspaceRegister
      onRegistered={() => setPage("login")}
      onLogin={() => setPage("login")}
    />
  );
}