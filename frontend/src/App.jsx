import React from "react";
import { CommandPalette } from "./components/CommandPalette";
import { CustomerDrawer } from "./components/CustomerDrawer";
import { Sidebar } from "./components/Sidebar";
import { Topbar } from "./components/Topbar";
import { MviProvider, useMvi } from "./mvi/store";
import { ArchitectureScreen } from "./screens/ArchitectureScreen";
import { BatchScoringScreen } from "./screens/BatchScoringScreen";
import { CloudOpsScreen } from "./screens/CloudOpsScreen";
import { CohortsScreen } from "./screens/CohortsScreen";
import { CopyrightScreen } from "./screens/CopyrightScreen";
import { CustomersScreen } from "./screens/CustomersScreen";
import { EdaScreen } from "./screens/EdaScreen";
import { ModelLabScreen } from "./screens/ModelLabScreen";
import { OverviewScreen } from "./screens/OverviewScreen";
import { PlaybooksScreen } from "./screens/PlaybooksScreen";
import { SimulatorScreen } from "./screens/SimulatorScreen";

const SCREEN_COMPONENTS = {
  overview: OverviewScreen,
  customers: CustomersScreen,
  eda: EdaScreen,
  cohorts: CohortsScreen,
  simulator: SimulatorScreen,
  batch: BatchScoringScreen,
  campaigns: PlaybooksScreen,
  modellab: ModelLabScreen,
  architecture: ArchitectureScreen,
  cloudops: CloudOpsScreen,
  copyright: CopyrightScreen,
};

function WorkspaceShell() {
  const { model } = useMvi();
  const ActiveScreen = SCREEN_COMPONENTS[model.ui.activeScreen] || OverviewScreen;

  return (
    <div className="app-shell">
      <Sidebar />
      <div className="main-col">
        <Topbar />
        <main className="screen-stage" key={model.ui.activeScreen}>
          <ActiveScreen />
        </main>
      </div>
      <CustomerDrawer />
      <CommandPalette />
      {model.ui.toasts.length > 0 && (
        <div className="toast-stack">
          {model.ui.toasts.map((t) => (
            <div className="toast" key={t.id}>{t.message}</div>
          ))}
        </div>
      )}
    </div>
  );
}

export default function App() {
  return (
    <MviProvider>
      <WorkspaceShell />
    </MviProvider>
  );
}
