import React from "react";
import { createRoot } from "react-dom/client";
import { AppShell } from "./AppShell";

const rootEl = document.getElementById("root");
if (rootEl) {
  createRoot(rootEl).render(
    <React.StrictMode>
      <AppShell />
    </React.StrictMode>
  );
}
