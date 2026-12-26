
import { useState, useEffect } from "react";
import axios from "axios";

import {
  Activity,
  LayoutDashboard,
  Cpu,
  FileText,
  Settings,
  AlertTriangle,
  CheckCircle2,
  Gauge,
  Wrench,
  ArrowUpRight,
  Download,
  Menu,
  X,
  Loader2,
  TrendingUp,
  BarChart3,
  History,
  RefreshCw,
  ClipboardList,
  Search,
} from "lucide-react";

import {
  ResponsiveContainer,
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";

import "./App.css";

const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";


/* ==========================================
   MACHINE HEALTH GAUGE
   ========================================== */

function HealthGauge({ probability, prediction }) {

  const percentage = Math.min(
    100,
    Math.max(0, Number(probability) * 100)
  );

  const riskColor =
    percentage >= 55
      ? "#ef4444"
      : percentage >= 25
      ? "#f59e0b"
      : "#22c55e";

  const riskLabel =
    percentage >= 55
      ? "HIGH RISK"
      : percentage >= 25
      ? "ELEVATED RISK"
      : "LOW RISK";

  return (
    <div className="health-gauge">

      <div className="gauge-header">
        <div>
          <h3>Machine Health Monitor</h3>
          <p>AI-estimated failure probability</p>
        </div>
        <Gauge size={23} />
      </div>

      <div className="gauge-visual">

        <svg viewBox="0 0 200 125" className="gauge-svg">

          <path
            d="M 20 110 A 80 80 0 0 1 180 110"
            fill="none"
            stroke="#26384e"
            strokeWidth="14"
            strokeLinecap="round"
          />

          <path
            d="M 20 110 A 80 80 0 0 1 180 110"
            fill="none"
            stroke={riskColor}
            strokeWidth="14"
            strokeLinecap="round"
            pathLength="100"
            strokeDasharray={`${percentage} 100`}
            style={{
              transition: "stroke-dasharray 0.8s ease",
              filter: `drop-shadow(0 0 5px ${riskColor}55)`,
            }}
          />

        </svg>

        <div className="gauge-center">
          <strong>{percentage.toFixed(2)}%</strong>
          <span>FAILURE RISK</span>
        </div>

      </div>

      <div className="gauge-risk-label">
        <span
          className="risk-indicator"
          style={{ background: riskColor }}
        />
        <strong style={{ color: riskColor }}>
          {riskLabel}
        </strong>
      </div>

      <p className="gauge-description">
        {prediction === 1
          ? "The model has classified this assessment as a potential machine failure."
          : "The model has classified this assessment as normal operation."}
      </p>

    </div>
  );
}


/* ==========================================
   MAIN APPLICATION
   ========================================== */

function App() {

  // Application state

  const [activePage, setActivePage] = useState("Overview");
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const [form, setForm] = useState({
    air_temperature: "298.1",
    process_temperature: "308.5",
    rotational_speed: "1742",
    torque: "41.9",
    tool_wear: "9",
    machine_type: "M",
  });

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [history, setHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);

  const [reportLoading, setReportLoading] = useState(false);
  const [reportError, setReportError] = useState("");

  const [searchTerm, setSearchTerm] = useState("");


  // ==========================================
  // FETCH HISTORY
  // ==========================================

  const fetchHistory = async () => {

    setHistoryLoading(true);

    try {

      const response = await axios.get(
        `${API_URL}/predictions?limit=100`
      );

      setHistory(response.data.predictions || []);

    } catch (err) {

      console.error("History loading failed:", err);

    } finally {

      setHistoryLoading(false);

    }

  };


  useEffect(() => {
    fetchHistory();
  }, []);


  // ==========================================
  // FORM INPUT
  // ==========================================

  const handleInputChange = (event) => {

    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));

  };


  // ==========================================
  // MACHINE PREDICTION
  // ==========================================

  const handlePrediction = async (event) => {

    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);

    try {

      const payload = {
        air_temperature: Number(form.air_temperature),
        process_temperature: Number(form.process_temperature),
        rotational_speed: Number(form.rotational_speed),
        torque: Number(form.torque),
        tool_wear: Number(form.tool_wear),
        machine_type: form.machine_type,
      };

      const response = await axios.post(
        `${API_URL}/predict`,
        payload
      );

      setResult(response.data);

      await fetchHistory();

    } catch (err) {

      console.error("Prediction failed:", err);

      setError(
        err.response?.data?.detail ||
        "Unable to connect to MotorGuard. Check that the backend is running."
      );

    } finally {

      setLoading(false);

    }

  };


  // ==========================================
  // PDF DOWNLOADS
  // ==========================================

  const downloadReport = async (endpoint, filename) => {

    setReportLoading(true);
    setReportError("");

    try {

      const response = await axios.get(
        `${API_URL}${endpoint}`,
        {
          responseType: "blob",
        }
      );

      const pdfBlob = new Blob(
        [response.data],
        { type: "application/pdf" }
      );

      const downloadUrl = window.URL.createObjectURL(pdfBlob);

      const link = document.createElement("a");

      link.href = downloadUrl;
      link.download = filename;

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.setTimeout(() => {
        window.URL.revokeObjectURL(downloadUrl);
      }, 1000);

    } catch (err) {

      console.error("Report download failed:", err);

      setReportError(
        "Unable to generate the PDF report. Check the backend and try again."
      );

    } finally {

      setReportLoading(false);

    }

  };


  const downloadIndividualReport = (id) => {

    downloadReport(
      `/reports/predictions/${id}/pdf`,
      `MotorGuard_Assessment_${id}.pdf`
    );

  };


  const downloadHistoricalReport = () => {

    downloadReport(
      "/reports/history/pdf",
      "MotorGuard_Historical_Report.pdf"
    );

  };


  // ==========================================
  // STATISTICS
  // ==========================================

  const totalAssessments = history.length;

  const failureCount = history.filter(
    (item) => item.prediction === 1
  ).length;

  const normalCount = history.filter(
    (item) => item.prediction === 0
  ).length;

  const failureRate = totalAssessments
    ? (failureCount / totalAssessments) * 100
    : 0;

  const averageProbability = totalAssessments
    ? history.reduce(
        (sum, item) => sum + item.failure_probability,
        0
      ) / totalAssessments
    : 0;


  // ==========================================
  // ANALYTICS DATA
  // ==========================================

  const machineTypeData = ["L", "M", "H"].map((type) => {

    const machines = history.filter(
      (item) => item.machine_type === type
    );

    return {
      type,
      assessments: machines.length,
      failures: machines.filter(
        (item) => item.prediction === 1
      ).length,
    };

  });


  const chartData = [...history]
    .reverse()
    .map((item, index) => ({
      assessment: index + 1,
      probability: Number(
        (item.failure_probability * 100).toFixed(2)
      ),
    }));


  const recentHistory = history.slice(0, 10);


  const filteredHistory = history.filter((item) => {

    const search = searchTerm.toLowerCase();

    return (
      String(item.id).includes(search) ||
      item.status.toLowerCase().includes(search) ||
      item.machine_type.toLowerCase().includes(search)
    );

  });


  // ==========================================
  // STAT CARD
  // ==========================================

  const StatCard = ({
    title,
    value,
    subtitle,
    icon: Icon,
  }) => (

    <div className="stat-card">

      <div className="stat-card-top">
        <span>{title}</span>

        <div className="stat-icon">
          <Icon size={20} />
        </div>
      </div>

      <h2>{value}</h2>

      <p>{subtitle}</p>

    </div>

  );


  // ==========================================
  // PAGE HEADER
  // ==========================================

  const PageHeader = ({ title, description }) => (

    <div className="page-header">

      <div>
        <h1>{title}</h1>
        <p>{description}</p>
      </div>

      <button
        className="refresh-button"
        onClick={fetchHistory}
        type="button"
        disabled={historyLoading}
      >
        <RefreshCw
          size={17}
          className={historyLoading ? "spin" : ""}
        />
        Refresh
      </button>

    </div>

  );


  // ==========================================
  // HISTORY TABLE
  // ==========================================

  const renderHistoryTable = (records) => (

    <div className="table-wrapper">

      <table>

        <thead>
          <tr>
            <th>ID</th>
            <th>Machine</th>
            <th>Failure Probability</th>
            <th>Status</th>
            <th>Date</th>
            <th>Report</th>
          </tr>
        </thead>

        <tbody>

          {records.length === 0 ? (

            <tr>
              <td colSpan="6" className="empty-table">
                No assessment records available.
              </td>
            </tr>

          ) : (

            records.map((item) => (

              <tr key={item.id}>

                <td>#{item.id}</td>

                <td>Type {item.machine_type}</td>

                <td>
                  {(item.failure_probability * 100).toFixed(2)}%
                </td>

                <td>
                  <span
                    className={`status-badge ${
                      item.prediction === 1
                        ? "badge-danger"
                        : "badge-success"
                    }`}
                  >
                    {item.status}
                  </span>
                </td>

                <td>
                  {new Date(item.created_at).toLocaleString()}
                </td>

                <td>
                  <button
                    className="icon-button"
                    title="Download PDF"
                    type="button"
                    disabled={reportLoading}
                    onClick={() =>
                      downloadIndividualReport(item.id)
                    }
                  >
                    <Download size={17} />
                  </button>
                </td>

              </tr>

            ))

          )}

        </tbody>

      </table>

    </div>

  );


  // ==========================================
  // OVERVIEW PAGE
  // ==========================================

  const renderOverview = () => (

    <>

      <PageHeader
        title="Dashboard Overview"
        description="Monitor machine health and predict potential failures."
      />

      <div className="stats-grid">

        <StatCard
          title="Total Assessments"
          value={totalAssessments}
          subtitle="Recorded predictions"
          icon={ClipboardList}
        />

        <StatCard
          title="Normal Operations"
          value={normalCount}
          subtitle="Machines classified as normal"
          icon={CheckCircle2}
        />

        <StatCard
          title="Potential Failures"
          value={failureCount}
          subtitle="Machines flagged by the model"
          icon={AlertTriangle}
        />

        <StatCard
          title="Failure Rate"
          value={`${failureRate.toFixed(1)}%`}
          subtitle="Of recorded assessments"
          icon={TrendingUp}
        />

      </div>


      <div className="dashboard-grid">

        {/* INPUT FORM */}

        <div className="panel prediction-panel">

          <div className="panel-heading">

            <div>
              <h2>Machine Assessment</h2>
              <p>Enter machine operating measurements.</p>
            </div>

            <Cpu size={23} />

          </div>


          <form onSubmit={handlePrediction}>

            <div className="form-grid">

              <div className="form-group">
                <label>Air Temperature (K)</label>

                <input
                  type="number"
                  step="any"
                  name="air_temperature"
                  value={form.air_temperature}
                  onChange={handleInputChange}
                  required
                  min="250"
                  max="350"
                />
              </div>


              <div className="form-group">
                <label>Process Temperature (K)</label>

                <input
                  type="number"
                  step="any"
                  name="process_temperature"
                  value={form.process_temperature}
                  onChange={handleInputChange}
                  required
                  min="250"
                  max="400"
                />
              </div>


              <div className="form-group">
                <label>Rotational Speed (rpm)</label>

                <input
                  type="number"
                  step="any"
                  name="rotational_speed"
                  value={form.rotational_speed}
                  onChange={handleInputChange}
                  required
                  min="0.01"
                  max="10000"
                />
              </div>


              <div className="form-group">
                <label>Torque (Nm)</label>

                <input
                  type="number"
                  step="any"
                  name="torque"
                  value={form.torque}
                  onChange={handleInputChange}
                  required
                  min="0"
                  max="500"
                />
              </div>


              <div className="form-group">
                <label>Tool Wear (min)</label>

                <input
                  type="number"
                  step="any"
                  name="tool_wear"
                  value={form.tool_wear}
                  onChange={handleInputChange}
                  required
                  min="0"
                  max="1000"
                />
              </div>


              <div className="form-group">
                <label>Machine Type</label>

                <select
                  name="machine_type"
                  value={form.machine_type}
                  onChange={handleInputChange}
                >
                  <option value="L">Low (L)</option>
                  <option value="M">Medium (M)</option>
                  <option value="H">High (H)</option>
                </select>
              </div>

            </div>


            {error && (
              <div className="error-message">
                <AlertTriangle size={18} />
                {error}
              </div>
            )}


            <button
              className="predict-button"
              type="submit"
              disabled={loading}
            >

              {loading ? (
                <>
                  <Loader2 size={19} className="spin" />
                  Analysing Machine...
                </>
              ) : (
                <>
                  <Activity size={19} />
                  Predict Machine Condition
                </>
              )}

            </button>

          </form>

        </div>


        {/* RESULT PANEL */}

        <div className="panel result-panel">

          <div className="panel-heading">

            <div>
              <h2>Prediction Result</h2>
              <p>AI-powered machine condition assessment.</p>
            </div>

            <Gauge size={23} />

          </div>


          {!result ? (

            <div className="empty-state">
              <Activity size={45} />
              <h3>Awaiting Assessment</h3>
              <p>
                Enter machine measurements and run a prediction
                to see the results here.
              </p>
            </div>

          ) : (

            <div className="result-content">

              <div
                className={`result-status ${
                  result.prediction === 1
                    ? "failure-status"
                    : "normal-status"
                }`}
              >

                {result.prediction === 1
                  ? <AlertTriangle size={27} />
                  : <CheckCircle2 size={27} />}

                <div>
                  <h3>{result.status}</h3>
                  <span>Assessment #{result.id}</span>
                </div>

              </div>


              <HealthGauge
                probability={result.failure_probability}
                prediction={result.prediction}
              />


              <div className="recommendation-box">

                <div className="recommendation-heading">
                  <Wrench size={18} />
                  <strong>Maintenance Recommendation</strong>
                </div>

                <p>{result.recommendation}</p>

              </div>


              <button
                className="predict-button"
                type="button"
                disabled={reportLoading}
                onClick={() =>
                  downloadIndividualReport(result.id)
                }
              >

                {reportLoading ? (
                  <>
                    <Loader2 size={18} className="spin" />
                    Generating Report...
                  </>
                ) : (
                  <>
                    <Download size={18} />
                    Download Assessment PDF
                  </>
                )}

              </button>


              {reportError && (
                <p className="error-message">
                  {reportError}
                </p>
              )}

            </div>

          )}

        </div>

      </div>


      {/* RECENT ASSESSMENTS */}

      <div className="panel history-panel">

        <div className="panel-heading">

          <div>
            <h2>Recent Assessments</h2>
            <p>Latest machine prediction records.</p>
          </div>

          <button
            className="text-button"
            onClick={() => setActivePage("Predictions")}
          >
            View All
            <ArrowUpRight size={17} />
          </button>

        </div>

        {renderHistoryTable(recentHistory)}

      </div>

    </>

  );


  // ==========================================
  // PREDICTIONS PAGE
  // ==========================================

  const renderPredictions = () => (

    <>

      <PageHeader
        title="Prediction History"
        description="View and download previously recorded machine assessments."
      />

      <div className="panel history-panel">

        <div className="panel-heading">

          <div>
            <h2>All Assessments</h2>
            <p>{history.length} recorded assessments.</p>
          </div>

          <div className="search-box">
            <Search size={17} />

            <input
              type="text"
              placeholder="Search ID, status or machine..."
              value={searchTerm}
              onChange={(event) =>
                setSearchTerm(event.target.value)
              }
            />
          </div>

        </div>

        {historyLoading ? (
          <div className="loading-state">
            <Loader2 className="spin" />
            Loading prediction history...
          </div>
        ) : (
          renderHistoryTable(filteredHistory)
        )}

      </div>

    </>

  );


  // ==========================================
  // ANALYTICS PAGE
  // ==========================================

  const renderAnalytics = () => (

    <>

      <PageHeader
        title="Machine Analytics"
        description="Explore machine assessment patterns and model predictions."
      />

      <div className="stats-grid">

        <StatCard
          title="Average Failure Probability"
          value={`${(averageProbability * 100).toFixed(2)}%`}
          subtitle="Across recorded assessments"
          icon={Gauge}
        />

        <StatCard
          title="Failure Rate"
          value={`${failureRate.toFixed(2)}%`}
          subtitle="Recorded failure predictions"
          icon={TrendingUp}
        />

        <StatCard
          title="Total Assessments"
          value={totalAssessments}
          subtitle="Historical records"
          icon={History}
        />

        <StatCard
          title="Failure Alerts"
          value={failureCount}
          subtitle="Potential failures detected"
          icon={AlertTriangle}
        />

      </div>


      <div className="panel chart-panel">

        <div className="panel-heading">
          <div>
            <h2>Failure Probability Trend</h2>
            <p>Failure probability across recorded assessments.</p>
          </div>

          <Activity size={22} />
        </div>


        {chartData.length === 0 ? (

          <div className="empty-state">
            No analytics data available yet.
          </div>

        ) : (

          <div className="chart-container">

            <ResponsiveContainer width="100%" height={300}>

              <AreaChart data={chartData}>

                <defs>
                  <linearGradient
                    id="probabilityGradient"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop
                      offset="5%"
                      stopColor="#38bdf8"
                      stopOpacity={0.35}
                    />
                    <stop
                      offset="95%"
                      stopColor="#38bdf8"
                      stopOpacity={0}
                    />
                  </linearGradient>
                </defs>

                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#334155"
                />

                <XAxis
                  dataKey="assessment"
                  stroke="#94a3b8"
                />

                <YAxis
                  domain={[0, 100]}
                  stroke="#94a3b8"
                  unit="%"
                />

                <Tooltip />

                <Area
                  type="monotone"
                  dataKey="probability"
                  stroke="#38bdf8"
                  strokeWidth={2}
                  fill="url(#probabilityGradient)"
                  name="Failure Probability"
                />

              </AreaChart>

            </ResponsiveContainer>

          </div>

        )}

      </div>


      <div className="panel chart-panel">

        <div className="panel-heading">
          <div>
            <h2>Machine Type Analysis</h2>
            <p>Assessments and failure counts by machine type.</p>
          </div>

          <BarChart3 size={22} />
        </div>


        <div className="chart-container">

          <ResponsiveContainer width="100%" height={300}>

            <BarChart data={machineTypeData}>

              <CartesianGrid
                strokeDasharray="3 3"
                stroke="#334155"
              />

              <XAxis
                dataKey="type"
                stroke="#94a3b8"
              />

              <YAxis stroke="#94a3b8" />

              <Tooltip />

              <Legend />

              <Bar
                dataKey="assessments"
                fill="#38bdf8"
                name="Assessments"
                radius={[5, 5, 0, 0]}
              />

              <Bar
                dataKey="failures"
                fill="#f87171"
                name="Potential Failures"
                radius={[5, 5, 0, 0]}
              />

            </BarChart>

          </ResponsiveContainer>

        </div>

      </div>


      <div className="panel history-panel">

        <div className="panel-heading">
          <div>
            <h2>Machine Type Breakdown</h2>
            <p>Summary of recorded assessments.</p>
          </div>
        </div>

        <div className="table-wrapper">

          <table>
            <thead>
              <tr>
                <th>Machine Type</th>
                <th>Assessments</th>
                <th>Potential Failures</th>
              </tr>
            </thead>

            <tbody>
              {machineTypeData.map((item) => (
                <tr key={item.type}>
                  <td>Type {item.type}</td>
                  <td>{item.assessments}</td>
                  <td>{item.failures}</td>
                </tr>
              ))}
            </tbody>
          </table>

        </div>

      </div>

    </>

  );


  // ==========================================
  // REPORTS PAGE
  // ==========================================

  const renderReports = () => (

    <>

      <PageHeader
        title="PDF Reports"
        description="Generate and download machine assessment reports."
      />

      <div className="stats-grid">

        <StatCard
          title="Total Assessments"
          value={totalAssessments}
          subtitle="Records in the database"
          icon={ClipboardList}
        />

        <StatCard
          title="Normal Operations"
          value={normalCount}
          subtitle="Normal predictions"
          icon={CheckCircle2}
        />

        <StatCard
          title="Potential Failures"
          value={failureCount}
          subtitle="Failure predictions"
          icon={AlertTriangle}
        />

        <StatCard
          title="Failure Rate"
          value={`${failureRate.toFixed(1)}%`}
          subtitle="Of recorded assessments"
          icon={TrendingUp}
        />

      </div>


      <div className="panel report-panel">

        <div className="panel-heading">

          <div>
            <h2>Historical Report</h2>
            <p>
              Generate a PDF containing historical assessments,
              statistics and machine-type analysis.
            </p>
          </div>

          <FileText size={26} />

        </div>


        <button
          className="predict-button"
          type="button"
          disabled={reportLoading || totalAssessments === 0}
          onClick={downloadHistoricalReport}
        >

          {reportLoading ? (
            <>
              <Loader2 size={18} className="spin" />
              Generating PDF...
            </>
          ) : (
            <>
              <Download size={18} />
              Download Historical Report
            </>
          )}

        </button>


        {reportError && (
          <div className="error-message">
            <AlertTriangle size={18} />
            {reportError}
          </div>
        )}

      </div>


      <div className="panel history-panel">

        <div className="panel-heading">
          <div>
            <h2>Individual Assessment Reports</h2>
            <p>Download a separate PDF for each assessment.</p>
          </div>

          <Download size={22} />
        </div>

        {renderHistoryTable(history)}

      </div>

    </>

  );


  // ==========================================
  // SETTINGS PAGE
  // ==========================================

  const renderSettings = () => (

    <>

      <PageHeader
        title="Settings"
        description="MotorGuard system information and configuration."
      />

      <div className="panel settings-panel">

        <div className="panel-heading">
          <div>
            <h2>System Information</h2>
            <p>Current application configuration.</p>
          </div>

          <Settings size={23} />
        </div>


        <div className="settings-list">

          <div>
            <span>Application</span>
            <strong>MotorGuard</strong>
          </div>

          <div>
            <span>Backend API</span>
            <strong>{API_URL}</strong>
          </div>

          <div>
            <span>Prediction Model</span>
            <strong>XGBoost</strong>
          </div>

          <div>
            <span>Decision Threshold</span>
            <strong>55%</strong>
          </div>

          <div>
            <span>Database</span>
            <strong>SQLite</strong>
          </div>

          <div>
            <span>API Documentation</span>
            <a
              href={`${API_URL}/docs`}
              target="_blank"
              rel="noreferrer"
            >
              Open API Documentation
            </a>
          </div>

        </div>

      </div>

    </>

  );


  // ==========================================
  // NAVIGATION
  // ==========================================

  const navigationItems = [
    { name: "Overview", icon: LayoutDashboard },
    { name: "Predictions", icon: Activity },
    { name: "Analytics", icon: BarChart3 },
    { name: "Reports", icon: FileText },
    { name: "Settings", icon: Settings },
  ];


  const handleNavigation = (page) => {

    setActivePage(page);
    setSidebarOpen(false);
    setSearchTerm("");

    if (page === "Predictions" || page === "Reports") {
      fetchHistory();
    }

  };


  // ==========================================
  // MAIN RENDER
  // ==========================================

  return (

    <div className="app-container">


      {sidebarOpen && (
        <div
          className="sidebar-overlay"
          onClick={() => setSidebarOpen(false)}
        />
      )}


      {/* SIDEBAR */}

      <aside className={`sidebar ${sidebarOpen ? "open" : ""}`}>

        <div className="sidebar-brand">

          <div className="brand-icon">
            <Activity size={25} />
          </div>

          <div>
            <h2>MotorGuard</h2>
            <span>Predictive Intelligence</span>
          </div>

          <button
            className="mobile-close"
            onClick={() => setSidebarOpen(false)}
          >
            <X size={20} />
          </button>

        </div>


        <div className="sidebar-section">

          <span className="sidebar-label">MAIN MENU</span>

          <nav>

            {navigationItems.map((item) => {

              const Icon = item.icon;

              return (

                <button
                  key={item.name}
                  className={`nav-item ${
                    activePage === item.name ? "active" : ""
                  }`}
                  onClick={() => handleNavigation(item.name)}
                >

                  <Icon size={19} />
                  <span>{item.name}</span>

                </button>

              );

            })}

          </nav>

        </div>


        <div className="sidebar-footer">

          <div className="system-indicator" />

          <div>
            <strong>MotorGuard API</strong>
            <span>Local application</span>
          </div>

        </div>

      </aside>


      {/* MAIN CONTENT */}

      <main className="main-content">


        <header className="topbar">

          <button
            className="mobile-menu"
            onClick={() => setSidebarOpen(true)}
          >
            <Menu size={23} />
          </button>


          <div className="breadcrumb">
            <span>MotorGuard</span>
            <span>/</span>
            <strong>{activePage}</strong>
          </div>


          <div className="topbar-actions">

            <button
              className="icon-button"
              title="Refresh history"
              onClick={fetchHistory}
            >
              <RefreshCw size={18} />
            </button>

            <div className="user-avatar">MG</div>

          </div>

        </header>


        <div className="page-content">

          {activePage === "Overview" && renderOverview()}

          {activePage === "Predictions" && renderPredictions()}

          {activePage === "Analytics" && renderAnalytics()}

          {activePage === "Reports" && renderReports()}

          {activePage === "Settings" && renderSettings()}

        </div>


        <footer className="app-footer">
          <span>MotorGuard Predictive Maintenance System</span>
          <span>AI-powered machine monitoring</span>
        </footer>

      </main>

    </div>

  );

}

export default App;
