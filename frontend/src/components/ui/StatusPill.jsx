import React from "react";

export function StatusPill({ variant = "Info", children }) {
  return <span className={`pill pill-${variant}`}>{children}</span>;
}
