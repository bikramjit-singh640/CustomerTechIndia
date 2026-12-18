import React from "react";
import { SCREEN_REGISTRY } from "../mvi/state";
import { useMvi } from "../mvi/store";
import { ScreenIcon } from "./ui/Icons";

const GROUPS = [
  "Analytics & Intelligence",
  "AI Prediction & Action",
  "ML, Architecture & Cloud",
  "Governance & Ownership",
];

export function Sidebar() {
  const { model, intents } = useMvi();
  const active = model.ui.activeScreen;

  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-row">
          <div className="brand-orb">CT</div>
          <div>
            <div className="brand-name">CustomerTech India</div>
            <div className="brand-sub">AI Retention Suite · MVI v2.1</div>
          </div>
        </div>
      </div>

      {GROUPS.map((groupName) => (
        <React.Fragment key={groupName}>
          <div className="nav-section">{groupName}</div>
          {SCREEN_REGISTRY.filter((s) => s.group === groupName).map((screen) => (
            <button
              key={screen.key}
              className={`nav-item ${active === screen.key ? "active" : ""}`}
              onClick={() => intents.navigate(screen.key)}
            >
              <span className="nav-left">
                <ScreenIcon name={screen.key} size={15} />
                <span>{screen.label}</span>
              </span>
              <span className="nav-badge">{screen.num}</span>
            </button>
          ))}
        </React.Fragment>
      ))}

      <div
        className="sidebar-author"
        onClick={() => intents.navigate("copyright")}
        title="View Copyright & Authorship"
      >
        <div style={{ color: "#f8fafc", fontWeight: 700 }}>© Bikramjit Singh</div>
        <div>UID: O24BCA160134 · BCA/2024</div>
      </div>
    </aside>
  );
}
