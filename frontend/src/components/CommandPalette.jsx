import React, { useState } from "react";
import { SCREEN_REGISTRY } from "../mvi/state";
import { useMvi } from "../mvi/store";
import { ScreenIcon } from "./ui/Icons";

export function CommandPalette() {
  const { model, intents } = useMvi();
  const [query, setQuery] = useState("");

  if (!model.ui.commandOpen) return null;

  const q = query.trim().toLowerCase();
  const matches = SCREEN_REGISTRY.filter(
    (s) => s.label.toLowerCase().includes(q) || s.subtitle.toLowerCase().includes(q)
  );

  return (
    <div className="cmd-backdrop" onClick={() => intents.toggleCommand(false)}>
      <div className="cmd-box" onClick={(e) => e.stopPropagation()}>
        <div style={{ padding: "12px 14px" }}>
          <input
            autoFocus
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Jump to any of the 11 screens (e.g., Batch, Model Lab, Copyright)..."
          />
        </div>
        <div style={{ maxHeight: 360, overflowY: "auto" }}>
          {matches.map((s) => (
            <button
              key={s.key}
              className="cmd-item"
              onClick={() => {
                setQuery("");
                intents.navigate(s.key);
              }}
            >
              <span style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <ScreenIcon name={s.key} size={15} />
                <span>
                  <strong>{s.label}</strong>
                  <div className="card-sub">{s.group}</div>
                </span>
              </span>
              <span className="kbd">{s.num}</span>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
