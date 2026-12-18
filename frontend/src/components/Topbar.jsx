import React from "react";
import { SCREEN_REGISTRY } from "../mvi/state";
import { useMvi } from "../mvi/store";
import { ScreenIcon } from "./ui/Icons";
import { StatusPill } from "./ui/StatusPill";

export function Topbar() {
  const { model, intents } = useMvi();
  const meta = SCREEN_REGISTRY.find((s) => s.key === model.ui.activeScreen) || SCREEN_REGISTRY[0];
  const health = model.health;

  return (
    <header className="topbar">
      <div>
        <div className="topbar-title">{meta.label}</div>
        <div className="topbar-sub">{meta.subtitle}</div>
      </div>

      <div className="topbar-actions">
        <button className="cmd-trigger" onClick={() => intents.toggleCommand(true)}>
          <ScreenIcon name="search" size={14} />
          <span>Quick Jump</span>
          <span className="kbd">⌘K</span>
        </button>

        <StatusPill variant={health?.status === "ok" ? "Low" : "Medium"}>
          <span className="dot" />
          <span>
            {health ? `API ${health.status.toUpperCase()} (${health.environment})` : "Connecting..."}
          </span>
        </StatusPill>

        <button
          className="btn btn-outline btn-sm"
          onClick={intents.toggleTheme}
          title="Switch Obsidian / Daylight Theme"
        >
          <ScreenIcon name={model.ui.theme === "obsidian" ? "sun" : "moon"} size={14} />
          <span>{model.ui.theme === "obsidian" ? "Daylight" : "Obsidian"}</span>
        </button>

        <button className="btn btn-sm" onClick={() => intents.navigate("simulator")}>
          + Score Customer
        </button>
      </div>
    </header>
  );
}
