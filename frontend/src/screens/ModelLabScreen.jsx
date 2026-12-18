import React, { useState } from "react";
import { StatusPill } from "../components/ui/StatusPill";
import { useMvi } from "../mvi/store";

export function ModelLabScreen() {
  const { model } = useMvi();
  const [fnCost, setFnCost] = useState(5000);
  const [fpCost, setFpCost] = useState(300);

  const mdl = model.analytics?.model;
  if (!mdl) return <div className="card">Loading ML evaluation metrics...</div>;

  const cm = mdl.selected_metrics.confusion_matrix;
  const totalFn = cm.fn * fnCost;
  const totalFp = cm.fp * fpCost;
  const netSaved = cm.tp * (fnCost - fpCost);

  return (
    <div>
      <div className="card">
        <div className="card-head">
          <div>
            <div className="card-title">Classifier Comparison &amp; Evaluation Metrics (Activities 6 &amp; 7)</div>
            <div className="card-sub">80/20 Stratified Split (Train n=1,200 | Test n=300) · Leakage-free ColumnTransformer</div>
          </div>
          <StatusPill variant="Low">Selected: {mdl.selected_model} (Highest F1 &amp; AUC)</StatusPill>
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Model Candidate</th>
                <th>Accuracy</th>
                <th>Precision</th>
                <th>Recall</th>
                <th>F1-Score</th>
                <th>ROC-AUC</th>
                <th>Confusion Matrix (TN / FP / FN / TP)</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(mdl.candidate_comparison).map(([name, val]) => {
                const c = val.confusion_matrix;
                return (
                  <tr key={name}>
                    <td>
                      <strong>{name}</strong>{" "}
                      {name === mdl.selected_model && <StatusPill variant="Info">Selected</StatusPill>}
                    </td>
                    <td>{(val.accuracy * 100).toFixed(2)}%</td>
                    <td>{(val.precision * 100).toFixed(2)}%</td>
                    <td><strong>{(val.recall * 100).toFixed(2)}%</strong></td>
                    <td><strong>{(val.f1_score * 100).toFixed(2)}%</strong></td>
                    <td>{val.roc_auc.toFixed(4)}</td>
                    <td>TN={c.tn}, FP={c.fp}, FN={c.fn}, TP={c.tp}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <div className="card-head">
          <div>
            <div className="card-title">Interactive Business Cost Impact Calculator (FN vs FP)</div>
            <div className="card-sub">Why False Negatives (missed churners) cost more than False Positives</div>
          </div>
        </div>
        <div className="grid-2" style={{ marginBottom: 0 }}>
          <div>
            <div className="field" style={{ marginBottom: 14 }}>
              <label>Cost of Missed Churn (False Negative): <strong>₹{fnCost.toLocaleString("en-IN")}</strong></label>
              <input
                type="range"
                min="1000"
                max="15000"
                step="500"
                value={fnCost}
                onChange={(e) => setFnCost(Number(e.target.value))}
                style={{ padding: 0, border: "none" }}
              />
            </div>
            <div className="field">
              <label>Cost of Unnecessary Offer (False Positive): <strong>₹{fpCost.toLocaleString("en-IN")}</strong></label>
              <input
                type="range"
                min="50"
                max="1500"
                step="50"
                value={fpCost}
                onChange={(e) => setFpCost(Number(e.target.value))}
                style={{ padding: 0, border: "none" }}
              />
            </div>
          </div>
          <div style={{ background: "var(--surface-alt)", border: "1px solid var(--border)", borderRadius: 10, padding: 14 }}>
            <div style={{ fontSize: "0.84rem", fontWeight: 700, marginBottom: 6 }}>Test Set Error Cost Breakdown (n=300):</div>
            <ul className="clean-list">
              <li>Missed Churners (<strong>FN={cm.fn}</strong>): <strong>₹{totalFn.toLocaleString("en-IN")}</strong></li>
              <li>False Alarms (<strong>FP={cm.fp}</strong>): <strong>₹{totalFp.toLocaleString("en-IN")}</strong></li>
              <li>Net Value Protected (<strong>TP={cm.tp}</strong>): <strong style={{ color: "var(--low)" }}>₹{netSaved.toLocaleString("en-IN")}</strong></li>
            </ul>
          </div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <div className="card-title" style={{ marginBottom: 10 }}>Confusion Matrix (Test n=300)</div>
          <div className="img-frame"><img src="/outputs/confusion_matrix.png" alt="Confusion Matrix" /></div>
        </div>
        <div className="card">
          <div className="card-title" style={{ marginBottom: 10 }}>Top 10 Predictive Log-Odds Drivers</div>
          <div className="img-frame"><img src="/outputs/feature_importance.png" alt="Feature Importance" /></div>
        </div>
      </div>
    </div>
  );
}
