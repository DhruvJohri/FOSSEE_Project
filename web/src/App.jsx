import React, { useEffect, useMemo, useState } from "react";
import {
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  Tooltip
} from "chart.js";
import { Bar } from "react-chartjs-2";
import {
  getEquipment,
  getHistory,
  getLatestSummary,
  getReportUrl,
  uploadCsv
} from "./api.js";

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip, Legend);

const emptySummary = {
  id: null,
  uploaded_at: "",
  original_name: "",
  summary: {
    total_count: 0,
    averages: { flowrate: 0, pressure: 0, temperature: 0 },
    type_distribution: {}
  }
};

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("chemviz-token") || "");
  const [file, setFile] = useState(null);
  const [summary, setSummary] = useState(emptySummary);
  const [equipment, setEquipment] = useState([]);
  const [history, setHistory] = useState([]);
  const [status, setStatus] = useState("");

  useEffect(() => {
    if (!token) {
      return;
    }
    localStorage.setItem("chemviz-token", token);
    loadLatest();
    loadHistory();
  }, [token]);

  const loadLatest = async () => {
    try {
      const latest = await getLatestSummary(token);
      setSummary(latest);
      if (latest?.id) {
        const items = await getEquipment(latest.id, token);
        setEquipment(items);
      }
    } catch (err) {
      setStatus(err.message);
    }
  };

  const loadHistory = async () => {
    try {
      const items = await getHistory(token);
      setHistory(items);
    } catch (err) {
      setStatus(err.message);
    }
  };

  const onUpload = async () => {
    if (!file) {
      setStatus("Please select a CSV file first.");
      return;
    }
    try {
      setStatus("Uploading...");
      const data = await uploadCsv(file, token);
      setSummary(data);
      const items = await getEquipment(data.id, token);
      setEquipment(items);
      await loadHistory();
      setStatus("Upload complete.");
    } catch (err) {
      setStatus(err.message);
    }
  };

  const onHistorySelect = async (datasetId) => {
    try {
      const selected = history.find((item) => item.id === datasetId);
      if (selected) {
        setSummary(selected);
        const items = await getEquipment(datasetId, token);
        setEquipment(items);
      }
    } catch (err) {
      setStatus(err.message);
    }
  };

  const distributionData = useMemo(() => {
    const dist = summary.summary?.type_distribution || {};
    return {
      labels: Object.keys(dist),
      datasets: [
        {
          label: "Equipment Count",
          data: Object.values(dist),
          backgroundColor: "#5B8DEF"
        }
      ]
    };
  }, [summary]);

  const averagesData = useMemo(() => {
    const averages = summary.summary?.averages || {};
    return {
      labels: ["Flowrate", "Pressure", "Temperature"],
      datasets: [
        {
          label: "Average Values",
          data: [
            averages.flowrate || 0,
            averages.pressure || 0,
            averages.temperature || 0
          ],
          backgroundColor: "#F28C28"
        }
      ]
    };
  }, [summary]);

  return (
    <div className="app">
      <header className="hero">
        <div>
          <p className="eyebrow">Chemical Equipment Analytics</p>
          <h1>Chemical Equipment Parameter Visualizer</h1>
          <p className="subtitle">
            Upload CSV datasets, explore equipment distributions, and generate
            PDF summaries across web and desktop.
          </p>
        </div>
        <div className="token-box">
          <label>API Token</label>
          <input
            value={token}
            onChange={(event) => setToken(event.target.value)}
            placeholder="Paste DRF token"
          />
          <small>
            Obtain a token via <code>/api/token/</code> using your Django user.
          </small>
        </div>
      </header>

      <main className="layout">
        <section className="panel">
          <h2>Upload Dataset</h2>
          <div className="upload-row">
            <input
              type="file"
              accept=".csv"
              onChange={(event) => setFile(event.target.files?.[0] || null)}
            />
            <button onClick={onUpload}>Upload CSV</button>
          </div>
          <div className="status">{status}</div>

          <div className="summary-card">
            <h3>Latest Summary</h3>
            <p>
              <strong>Dataset:</strong> {summary.original_name || "—"}
            </p>
            <p>
              <strong>Uploaded:</strong>{" "}
              {summary.uploaded_at ? new Date(summary.uploaded_at).toLocaleString() : "—"}
            </p>
            <p>
              <strong>Total Equipment:</strong>{" "}
              {summary.summary?.total_count ?? 0}
            </p>
            <p>
              <strong>Avg Flowrate:</strong>{" "}
              {(summary.summary?.averages?.flowrate ?? 0).toFixed(2)}
            </p>
            <p>
              <strong>Avg Pressure:</strong>{" "}
              {(summary.summary?.averages?.pressure ?? 0).toFixed(2)}
            </p>
            <p>
              <strong>Avg Temperature:</strong>{" "}
              {(summary.summary?.averages?.temperature ?? 0).toFixed(2)}
            </p>
            {summary.id && (
              <a
                className="button-link"
                href={getReportUrl(summary.id)}
                target="_blank"
                rel="noreferrer"
              >
                Download PDF Report
              </a>
            )}
          </div>

          <div className="history">
            <h3>Recent Datasets</h3>
            <div className="history-list">
              {history.map((item) => (
                <button
                  key={item.id}
                  className={item.id === summary.id ? "active" : ""}
                  onClick={() => onHistorySelect(item.id)}
                >
                  {item.original_name}
                </button>
              ))}
            </div>
          </div>
        </section>

        <section className="panel wide">
          <div className="charts">
            <div className="chart-card">
              <h3>Equipment Type Distribution</h3>
              <Bar data={distributionData} />
            </div>
            <div className="chart-card">
              <h3>Average Parameter Values</h3>
              <Bar data={averagesData} />
            </div>
          </div>

          <div className="table-wrap">
            <h3>Equipment Table</h3>
            <table>
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Type</th>
                  <th>Flowrate</th>
                  <th>Pressure</th>
                  <th>Temperature</th>
                </tr>
              </thead>
              <tbody>
                {equipment.map((item) => (
                  <tr key={item.id}>
                    <td>{item.name}</td>
                    <td>{item.equipment_type}</td>
                    <td>{item.flowrate ?? "—"}</td>
                    <td>{item.pressure ?? "—"}</td>
                    <td>{item.temperature ?? "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </main>
    </div>
  );
}
