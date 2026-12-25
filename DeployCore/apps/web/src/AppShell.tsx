import React, { useState } from "react";

type RouteKey = "projects" | "pipelines" | "logs" | "dashboards" | "incidents" | "settings";

const NAV_ITEMS: { key: RouteKey; label: string; module: string }[] = [
  { key: "projects", label: "Projects", module: "F1" },
  { key: "pipelines", label: "Pipelines", module: "F2" },
  { key: "logs", label: "Logs", module: "F3" },
  { key: "dashboards", label: "Dashboards", module: "F4" },
  { key: "incidents", label: "Incidents & AI", module: "F5" },
  { key: "settings", label: "Settings", module: "F6" },
];

/**
 * F0 — App Shell & Design System (Wave 1)
 * Provides the unified navigation frame for F1–F6 modules and the GitHub login entry point.
 */
export function AppShell() {
  const [active, setActive] = useState<RouteKey>("projects");
  const current = NAV_ITEMS.find((item) => item.key === active) || NAV_ITEMS[0];

  return (
    <div style={{ display: "flex", minHeight: "100vh", fontFamily: "system-ui, sans-serif" }}>
      <aside style={{ width: 220, background: "#0f172a", color: "#f8fafc", padding: 20 }}>
        <h2 style={{ marginTop: 0 }}>DeployCore</h2>
        <nav style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          {NAV_ITEMS.map((item) => (
            <button
              key={item.key}
              onClick={() => setActive(item.key)}
              style={{
                textAlign: "left",
                padding: "8px 12px",
                border: "none",
                borderRadius: 6,
                cursor: "pointer",
                background: active === item.key ? "#2563eb" : "transparent",
                color: "#f8fafc",
              }}
            >
              {item.label} <small style={{ opacity: 0.7 }}>({item.module})</small>
            </button>
          ))}
        </nav>
      </aside>

      <main style={{ flex: 1, padding: 32, background: "#f8fafc", color: "#0f172a" }}>
        <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <h1>{current.label}</h1>
          <a
            href="/api/v1/auth/github"
            style={{
              padding: "8px 14px",
              background: "#0f172a",
              color: "#ffffff",
              borderRadius: 6,
              textDecoration: "none",
            }}
          >
            Sign in with GitHub
          </a>
        </header>
        <p>
          Module <strong>{current.module}</strong> placeholder inside the F0 App Shell. Connect
          this view to the generated OpenAPI client from <code>contracts/openapi/</code>.
        </p>
      </main>
    </div>
  );
}
