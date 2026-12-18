import React from "react";
import { StatusPill } from "../components/ui/StatusPill";

const STACK_ATTRIBUTION = [
  ["Frontend Architecture", "React 18 + Vite 5 (MVI Pattern: Model-View-Intent)", "MIT License"],
  ["Backend API Framework", "FastAPI + Uvicorn + Pydantic v2", "MIT License"],
  ["Machine Learning & EDA", "scikit-learn, pandas, NumPy, matplotlib, joblib", "BSD-3-Clause"],
  ["Persistence & Testing", "SQLite 3 + pytest + httpx", "Public Domain / MIT"],
  ["Cloud Packaging", "Docker multi-stage build (Node 20 + Python 3.11-slim)", "Apache 2.0"],
];

export function CopyrightScreen() {
  return (
    <div>
      <div className="copyright-hero">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: 14 }}>
          <div>
            <StatusPill variant="Info">Official Copyright &amp; Authorship Record</StatusPill>
            <h2 style={{ fontSize: "1.45rem", fontWeight: 800, marginTop: 10 }}>
              © 2026 Bikramjit Singh. All Rights Reserved.
            </h2>
            <p className="card-sub" style={{ marginTop: 6, maxWidth: 740, fontSize: "0.88rem" }}>
              AI-Powered Customer Intelligence and Retention Platform (Project ID: <strong>BCA-S6-MAJOR-AI-001</strong>)
              designed, architected, and implemented independently by <strong>Bikramjit Singh</strong> as an academic
              Semester 6 Major Project under the Bachelor of Computer Applications (UG – BCA) curriculum.
            </p>
          </div>
          <div style={{ textAlign: "right" }}>
            <div style={{ fontSize: "0.78rem", color: "var(--muted)" }}>Enrolment / UID</div>
            <div style={{ fontSize: "1.15rem", fontWeight: 800, color: "var(--accent)" }}>O24BCA160134</div>
            <div style={{ fontSize: "0.78rem", color: "var(--muted)", marginTop: 4 }}>Batch 2024 – 2027 · Semester 6</div>
          </div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <div className="card-title" style={{ marginBottom: 10 }}>Author &amp; Academic Identification</div>
          <div className="table-wrap">
            <table>
              <tbody>
                <tr><th>Full Name</th><td><strong>Bikramjit Singh</strong></td></tr>
                <tr><th>University UID / Enrolment</th><td><strong>O24BCA160134</strong></td></tr>
                <tr><th>Program &amp; Batch</th><td>Bachelor of Computer Applications (UG – BCA) · Batch 2024</td></tr>
                <tr><th>Academic Semester</th><td>Semester 6 · Major Project (Passing Year: 2027)</td></tr>
                <tr><th>Project Code</th><td><code>BCA-S6-MAJOR-AI-001</code></td></tr>
                <tr><th>Case Organisation</th><td>CustomerTech India (Anonymised Industry Scenario)</td></tr>
                <tr><th>Integrated Domains</th><td>Business Analytics, Software Engineering, Machine Learning, Cloud-Native Development</td></tr>
                <tr><th>Architecture Style</th><td>React MVI (Model-View-Intent) + FastAPI REST + scikit-learn + SQLite</td></tr>
              </tbody>
            </table>
          </div>
        </div>

        <div className="card">
          <div className="card-title" style={{ marginBottom: 10 }}>Intellectual Property &amp; Usage Rights</div>
          <ul className="clean-list">
            <li>
              <strong>Original Software &amp; Documentation:</strong> All source modules (<code>src/</code>, <code>app/</code>,{" "}
              <code>frontend/src/</code>, <code>tests/</code>), analytical outputs, architectural diagrams, and workbook
              documentation are copyrighted by <strong>Bikramjit Singh (2026)</strong>.
            </li>
            <li>
              <strong>Academic Evaluation Permission:</strong> Permission is granted to university faculty, LMS evaluators,
              and academic review boards to inspect, execute, and evaluate this software for Semester 6 assessment.
            </li>
            <li>
              <strong>Data Privacy &amp; Anonymisation:</strong> All customer records (<code>CTI-10001</code>–<code>CTI-11500</code>)
              are synthetic and anonymised; no real personally identifiable information (PII) or proprietary client data is stored.
            </li>
            <li>
              <strong>Self-Driven Declaration:</strong> Completed independently without external mentor code authorship, following
              strict train-test leakage prevention and software boundary discipline.
            </li>
          </ul>
        </div>
      </div>

      <div className="card">
        <div className="card-title" style={{ marginBottom: 10 }}>Open-Source Technology Attribution</div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Layer</th><th>Technology / Library</th><th>License</th></tr>
            </thead>
            <tbody>
              {STACK_ATTRIBUTION.map(([layer, tech, lic]) => (
                <tr key={layer}>
                  <td><strong>{layer}</strong></td>
                  <td>{tech}</td>
                  <td><StatusPill variant="Low">{lic}</StatusPill></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
