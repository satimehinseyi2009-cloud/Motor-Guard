
import { useState, useEffect, useCallback } from "react";
import axios from "axios";

import {
  Activity,
  LayoutDashboard,
  Cpu,
  FileText,
  Settings,
  Search,
  AlertTriangle,
  CheckCircle2,
  Gauge,
  Wrench,
  ArrowUpRight,
  Download,
  Menu,
  X,
  Loader2,
  LogOut,
  Lock,
  User,
  Mail,
  Eye,
  EyeOff,
  RefreshCw,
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
} from "recharts";

import {
  createUserWithEmailAndPassword,
  signInWithEmailAndPassword,
  signOut,
  onAuthStateChanged,
} from "firebase/auth";

import { auth } from "./firebase";
import "./App.css";

const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";


/* ==========================================
   AUTHENTICATION SCREEN
========================================== */

function AuthScreen({
  mode,
  setMode,
  email,
  setEmail,
  password,
  setPassword,
  loading,
  error,
  onSubmit,
}) {
  const [showPassword, setShowPassword] = useState(false);

  const isRegister = mode === "register";

  return (
    <div className="auth-page">
      <div className="auth-card">

        <div className="auth-brand">
          <div className="auth-logo">
            <Activity size={26} />
          </div>

          <div>
            <h1>MotorGuard</h1>
            <p>PREDICTIVE INTELLIGENCE</p>
          </div>
        </div>

        <h2>
          {isRegister ? "Create your account" : "Welcome back"}
        </h2>

        <p>
          {isRegister
            ? "Create an account to monitor your machines and manage your assessments."
            : "Log in to access your machine monitoring dashboard."}
        </p>

        <form className="auth-form" onSubmit={onSubmit}>

          <div>
            <label htmlFor="auth-email">Email address</label>

            <div className="auth-input-wrapper">
              <Mail size={17} />

              <input
                id="auth-email"
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="you@example.com"
                autoComplete="email"
                required
              />
            </div>
          </div>

          <div>
            <label htmlFor="auth-password">Password</label>

            <div className="auth-input-wrapper">
              <Lock size={17} />

              <input
                id="auth-password"
                type={showPassword ? "text" : "password"}
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                placeholder={
                  isRegister ? "At least 6 characters" : "Your password"
                }
                autoComplete={
                  isRegister ? "new-password" : "current-password"
                }
                minLength={isRegister ? 6 : 1}
                maxLength={128}
                required
              />

              <button
                type="button"
                className="icon-button"
                onClick={() => setShowPassword((previous) => !previous)}
                aria-label={showPassword ? "Hide password" : "Show password"}
              >
                {showPassword ? <EyeOff size={17} /> : <Eye size={17} />}
              </button>
            </div>
          </div>

          {error && (
            <div className="error-message" role="alert">
              <AlertTriangle size={17} />
              <span>{error}</span>
            </div>
          )}

          <button type="submit" disabled={loading}>
            {loading ? (
              <>
                <Loader2 size={17} className="spin" />
                Please wait...
              </>
            ) : (
              isRegister ? "Create account" : "Log in"
            )}
          </button>

        </form>

        <div className="auth-switch">
          {isRegister
            ? "Already have an account? "
            : "New to MotorGuard? "}

          <button
            type="button"
            onClick={() => setMode(isRegister ? "login" : "register")}
          >
            {isRegister ? "Log in" : "Create an account"}
          </button>
        </div>

      </div>
    </div>
  );
}


/* ==========================================
   MACHINE HEALTH GAUGE
========================================== */

function HealthGauge({ failureProbability = 0 }) {
  const health = Math.max(
    0,
    Math.min(100, 100 - failureProbability)
  );

  const riskColor =
    failureProbability >= 55 ? "#ef4444" : "#22c55e";

  return (
    <div className="health-gauge">

      <div className="gauge-header">
        <div>
          <h3>Machine health</h3>
          <p>Estimated operating condition</p>
        </div>

        <Gauge size={20} />
      </div>

      <div className="gauge-visual">
        <svg
          className="gauge-svg"
          viewBox="0 0 200 120"
          role="img"
          aria-label={`Estimated machine health ${health.toFixed(0)} percent`}
        >
          <path
            d="M 20 100 A 80 80 0 0 1 180 100"
            fill="none"
            stroke="#26354b"
            strokeWidth="13"
            strokeLinecap="round"
          />

          <path
            d="M 20 100 A 80 80 0 0 1 180 100"
            fill="none"
            stroke={riskColor}
            strokeWidth="13"
            strokeLinecap="round"
            pathLength="100"
            strokeDasharray={`${health} 100`}
          />
        </svg>

        <div className="gauge-center">
          <strong>{health.toFixed(0)}%</strong>
          <span>HEALTH</span>
        </div>
      </div>

      <div className="gauge-risk-label">
        <span
          className="risk-indicator"
          style={{ background: riskColor }}
        />

        <strong style={{ color: riskColor }}>
          {failureProbability >= 55 ? "HIGH RISK" : "NORMAL RANGE"}
        </strong>
      </div>

      <p className="gauge-description">
        Estimated health based on the latest machine failure assessment.
      </p>

    </div>
  );
}


/* ==========================================
   STATISTIC CARD
========================================== */

function StatCard({ title, value, description, icon: Icon }) {
  return (
    <div className="stat-card">
      <div className="stat-card-top">
        <span>{title}</span>

        <div className="stat-icon">
          <Icon size={19} />
        </div>
      </div>

      <h2>{value}</h2>
      <p>{description}</p>
    </div>
  );
}


/* ==========================================
   MAIN APPLICATION
========================================== */

function App() {

  /* ==========================================
     FIREBASE AUTHENTICATION STATE
  ========================================== */

  const [token, setToken] = useState(null);
  const [currentUser, setCurrentUser] = useState(null);

  const [authChecking, setAuthChecking] = useState(true);
  const [authMode, setAuthMode] = useState("login");

  const [authEmail, setAuthEmail] = useState("");
  const [authPassword, setAuthPassword] = useState("");

  const [authLoading, setAuthLoading] = useState(false);
  const [authError, setAuthError] = useState("");


  /* ==========================================
     APPLICATION STATE
  ========================================== */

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


  /* ==========================================
     FIREBASE TOKEN HEADERS
  ========================================== */

  const getAuthHeaders = useCallback(async () => {
    const user = auth.currentUser;

    if (!user) {
      throw new Error("You are not logged in.");
    }

    const freshToken = await user.getIdToken();

    return {
      Authorization: `Bearer ${freshToken}`,
    };
  }, []);


  /* ==========================================
     FIREBASE SESSION LISTENER
  ========================================== */

  useEffect(() => {
    let active = true;

    const unsubscribe = onAuthStateChanged(
      auth,
      async (user) => {
        if (!active) return;

        if (user) {
          try {
            const idToken = await user.getIdToken();

            if (!active) return;

            setToken(idToken);

            setCurrentUser({
              user_id: user.uid,
              email: user.email,
            });

          } catch (error) {
            console.error("Firebase session error:", error);

            if (!active) return;

            setToken(null);
            setCurrentUser(null);
          }

        } else {
          setToken(null);
          setCurrentUser(null);
          setHistory([]);
          setResult(null);
        }

        if (active) {
          setAuthChecking(false);
        }
      }
    );

    return () => {
      active = false;
      unsubscribe();
    };
  }, []);


  /* ==========================================
     FIREBASE LOGOUT
  ========================================== */

  const handleLogout = async () => {
    try {
      await signOut(auth);

      setToken(null);
      setCurrentUser(null);

      setHistory([]);
      setResult(null);

      setError("");
      setReportError("");
      setAuthError("");

      setAuthEmail("");
      setAuthPassword("");
      setAuthMode("login");
      setActivePage("Overview");

    } catch (error) {
      console.error("Logout failed:", error);

      setAuthError("Unable to log out. Please try again.");
    }
  };


  /* ==========================================
     FIREBASE LOGIN AND REGISTRATION
  ========================================== */

  const handleAuthSubmit = async (event) => {
    event.preventDefault();

    setAuthLoading(true);
    setAuthError("");

    try {
      const email = authEmail.trim().toLowerCase();

      if (authMode === "register") {
        await createUserWithEmailAndPassword(
          auth,
          email,
          authPassword
        );
      } else {
        await signInWithEmailAndPassword(
          auth,
          email,
          authPassword
        );
      }

      setAuthPassword("");
      setHistory([]);
      setResult(null);
      setError("");

    } catch (err) {
      console.error("Firebase authentication error:", err);

      const messages = {
        "auth/email-already-in-use":
          "This email already has an account. Please log in.",

        "auth/invalid-email":
          "Please enter a valid email address.",

        "auth/weak-password":
          "Your password must contain at least 6 characters.",

        "auth/invalid-credential":
          "Incorrect email or password.",

        "auth/user-not-found":
          "No account exists with this email. Please register.",

        "auth/wrong-password":
          "Incorrect password. Please try again.",

        "auth/too-many-requests":
          "Too many attempts. Please try again later.",

        "auth/network-request-failed":
          "Network error. Check your internet connection.",

        "auth/operation-not-allowed":
          "Email and password authentication is not enabled.",

        "auth/invalid-api-key":
          "Firebase configuration is invalid. Check your frontend environment variables.",
      };

      setAuthError(
        messages[err.code] ||
        "Unable to authenticate. Please try again."
      );

    } finally {
      setAuthLoading(false);
    }
  };


  /* ==========================================
     FETCH PREDICTION HISTORY
  ========================================== */

  const fetchHistory = useCallback(async () => {
    if (!auth.currentUser) {
      setHistory([]);
      return;
    }

    setHistoryLoading(true);

    try {
      const response = await axios.get(
        `${API_URL}/predictions?limit=100`,
        {
          headers: await getAuthHeaders(),
        }
      );

      setHistory(response.data.predictions || []);

    } catch (err) {
      console.error("History loading failed:", err);

      if (err.response?.status === 401) {
        await handleLogout();
      }

    } finally {
      setHistoryLoading(false);
    }
  }, [getAuthHeaders]);


  useEffect(() => {
    if (token && !authChecking) {
      fetchHistory();
    }
  }, [token, authChecking, fetchHistory]);


  /* ==========================================
     FORM HANDLING
  ========================================== */

  const handleInputChange = (event) => {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  };


  /* ==========================================
     MACHINE FAILURE PREDICTION
  ========================================== */

  const handlePrediction = async (event) => {
    event.preventDefault();

    if (!auth.currentUser) return;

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
        payload,
        {
          headers: await getAuthHeaders(),
        }
      );

      setResult(response.data);

      await fetchHistory();

    } catch (err) {
      console.error("Prediction error:", err);

      if (err.response?.status === 401) {
        await handleLogout();
      } else {
        setError(
          err.response?.data?.detail ||
          "Unable to complete prediction. Please check your backend connection."
        );
      }

    } finally {
      setLoading(false);
    }
  };


  /* ==========================================
     PDF REPORT DOWNLOAD
  ========================================== */

  const downloadReport = async (url, filename) => {
    if (!auth.currentUser) return;

    setReportLoading(true);
    setReportError("");

    try {
      const response = await axios.get(
        `${API_URL}${url}`,
        {
          responseType: "blob",
          headers: await getAuthHeaders(),
        }
      );

      const blob = new Blob(
        [response.data],
        { type: "application/pdf" }
      );

      const downloadUrl = window.URL.createObjectURL(blob);
      const link = document.createElement("a");

      link.href = downloadUrl;
      link.download = filename;

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.URL.revokeObjectURL(downloadUrl);

    } catch (err) {
      console.error("Report download failed:", err);

      if (err.response?.status === 401) {
        await handleLogout();
      } else {
        setReportError(
          "Could not download the report. Please try again."
        );
      }

    } finally {
      setReportLoading(false);
    }
  };


  /* ==========================================
     DASHBOARD CALCULATIONS
  ========================================== */

  const totalPredictions = history.length;

  const failureCount = history.filter(
    (item) => Number(item.prediction) === 1
  ).length;

  const normalCount = history.filter(
    (item) => Number(item.prediction) === 0
  ).length;

  const averageRisk =
    totalPredictions > 0
      ? history.reduce(
          (sum, item) =>
            sum + Number(item.failure_probability || 0),
          0
        ) / totalPredictions
      : 0;

  const latestPrediction = history[0] || null;

  const chartData = [...history]
    .reverse()
    .slice(-10)
    .map((item, index) => ({
      name: `Test ${index + 1}`,
      risk: Number(
        (
          Number(item.failure_probability || 0) * 100
        ).toFixed(2)
      ),
    }));

  const filteredHistory = history.filter((item) => {
    const search = searchTerm.toLowerCase();

    return (
      String(item.status || "").toLowerCase().includes(search) ||
      String(item.machine_type || "").toLowerCase().includes(search) ||
      String(item.id || "").includes(search)
    );
  });


  /* ==========================================
     LOADING SCREEN
  ========================================== */

  if (authChecking) {
    return (
      <div className="auth-page">
        <div className="loading-state">
          <Loader2 size={28} className="spin" />
          Checking your MotorGuard session...
        </div>
      </div>
    );
  }


  /* ==========================================
     LOGIN SCREEN
  ========================================== */

  if (!token || !currentUser) {
    return (
      <AuthScreen
        mode={authMode}
        setMode={(mode) => {
          setAuthMode(mode);
          setAuthError("");
        }}
        email={authEmail}
        setEmail={setAuthEmail}
        password={authPassword}
        setPassword={setAuthPassword}
        loading={authLoading}
        error={authError}
        onSubmit={handleAuthSubmit}
      />
    );
  }


  /* ==========================================
     NAVIGATION
  ========================================== */

  const navigation = [
    {
      section: "MAIN MENU",
      items: [
        { name: "Overview", icon: LayoutDashboard },
        { name: "Predictions", icon: Cpu },
        { name: "Analytics", icon: Activity },
      ],
    },
    {
      section: "MANAGEMENT",
      items: [
        { name: "Reports", icon: FileText },
        { name: "Settings", icon: Settings },
      ],
    },
  ];


  /* ==========================================
     PAGE DESCRIPTIONS
  ========================================== */

  const pageDescriptions = {
    Overview:
      "Monitor machine health and predictive maintenance activity.",

    Predictions:
      "Assess machine operating conditions and estimate failure risk.",

    Analytics:
      "Explore trends and statistics from your machine assessments.",

    Reports:
      "Generate and download your machine assessment reports.",

    Settings:
      "Manage your account and view system information.",
  };


  /* ==========================================
     MAIN APPLICATION
  ========================================== */

  return (
    <div className="app-container">

      {/* MOBILE SIDEBAR OVERLAY */}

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
            <Activity size={24} />
          </div>

          <div>
            <h2>MotorGuard</h2>
            <span>PREDICTIVE INTELLIGENCE</span>
          </div>

          <button
            className="mobile-close"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close navigation"
          >
            <X size={20} />
          </button>

        </div>


        <div className="sidebar-section">

          {navigation.map((group) => (
            <div key={group.section}>

              <span className="sidebar-label">
                {group.section}
              </span>

              <nav>
                {group.items.map((item) => {
                  const Icon = item.icon;

                  return (
                    <button
                      key={item.name}
                      className={`nav-item ${
                        activePage === item.name ? "active" : ""
                      }`}
                      onClick={() => {
                        setActivePage(item.name);
                        setSidebarOpen(false);
                      }}
                    >
                      <Icon size={18} />
                      <span>{item.name}</span>
                    </button>
                  );
                })}
              </nav>

              <div style={{ height: 25 }} />

            </div>
          ))}

        </div>


        <div className="sidebar-footer">

          <span className="system-indicator" />

          <div>
            <strong>System operational</strong>
            <span>MotorGuard monitoring</span>
          </div>

        </div>

      </aside>


      {/* MAIN CONTENT */}

      <main className="main-content">

        {/* TOPBAR */}

        <header className="topbar">

          <button
            className="mobile-menu"
            onClick={() => setSidebarOpen(true)}
            aria-label="Open navigation"
          >
            <Menu size={21} />
          </button>

          <div className="breadcrumb">
            <span>MotorGuard</span>
            <span>/</span>
            <strong>{activePage}</strong>
          </div>

          <div className="topbar-actions">

            <span style={{ color: "#22c55e", fontSize: 11 }}>
              ● Live system
            </span>

            <button
              className="icon-button"
              title="Refresh prediction history"
              onClick={fetchHistory}
              disabled={historyLoading}
            >
              <RefreshCw
                size={17}
                className={historyLoading ? "spin" : ""}
              />
            </button>

            <div className="user-avatar">
              {currentUser?.email?.charAt(0).toUpperCase() || "U"}
            </div>

            <span className="user-email">
              {currentUser?.email}
            </span>

            <button
              className="icon-button"
              title="Log out"
              onClick={handleLogout}
            >
              <LogOut size={18} />
            </button>

          </div>

        </header>


        {/* PAGE CONTENT */}

        <section className="page-content">

          {/* PAGE HEADER */}

          <div className="page-header">

            <div>
              <h1>{activePage}</h1>
              <p>{pageDescriptions[activePage]}</p>
            </div>

            <button
              className="refresh-button"
              onClick={fetchHistory}
              disabled={historyLoading}
            >
              <RefreshCw
                size={15}
                className={historyLoading ? "spin" : ""}
              />
              Refresh data
            </button>

          </div>


          {/* ==========================================
              OVERVIEW
          ========================================== */}

          {activePage === "Overview" && (
            <>

              <div className="stats-grid">

                <StatCard
                  title="Total predictions"
                  value={totalPredictions}
                  description="Your recorded assessments"
                  icon={Activity}
                />

                <StatCard
                  title="Potential failures"
                  value={failureCount}
                  description="Assessments requiring attention"
                  icon={AlertTriangle}
                />

                <StatCard
                  title="Normal operations"
                  value={normalCount}
                  description="Assessments within normal range"
                  icon={CheckCircle2}
                />

                <StatCard
                  title="Average failure risk"
                  value={`${(averageRisk * 100).toFixed(2)}%`}
                  description="Across your assessments"
                  icon={Gauge}
                />

              </div>


              <div className="dashboard-grid">

                {/* FAILURE RISK CHART */}

                <div className="panel">

                  <div className="panel-heading">
                    <div>
                      <h2>Failure risk trend</h2>
                      <p>Recent machine assessments</p>
                    </div>

                    <Activity size={19} color="#60a5fa" />
                  </div>

                  {chartData.length > 0 ? (
                    <div className="chart-container">

                      <ResponsiveContainer width="100%" height="100%">
                        <AreaChart data={chartData}>

                          <defs>
                            <linearGradient
                              id="riskGradient"
                              x1="0"
                              y1="0"
                              x2="0"
                              y2="1"
                            >
                              <stop
                                offset="5%"
                                stopColor="#3b82f6"
                                stopOpacity={0.35}
                              />

                              <stop
                                offset="95%"
                                stopColor="#3b82f6"
                                stopOpacity={0}
                              />
                            </linearGradient>
                          </defs>

                          <CartesianGrid
                            strokeDasharray="3 3"
                            vertical={false}
                          />

                          <XAxis dataKey="name" />
                          <YAxis domain={[0, 100]} unit="%" />

                          <Tooltip
                            formatter={(value) => [
                              `${value}%`,
                              "Failure risk",
                            ]}
                          />

                          <Area
                            type="monotone"
                            dataKey="risk"
                            stroke="#3b82f6"
                            strokeWidth={2}
                            fill="url(#riskGradient)"
                          />

                        </AreaChart>
                      </ResponsiveContainer>

                    </div>
                  ) : (
                    <div className="empty-state">
                      <Activity size={34} />
                      <h3>No prediction data yet</h3>
                      <p>
                        Run your first machine assessment to see your risk trend.
                      </p>
                    </div>
                  )}

                </div>


                {/* LATEST MACHINE STATUS */}

                <div className="panel">

                  <div className="panel-heading">
                    <div>
                      <h2>Latest machine status</h2>
                      <p>Your most recent assessment</p>
                    </div>
                  </div>

                  {latestPrediction ? (
                    <>
                      <HealthGauge
                        failureProbability={
                          Number(
                            latestPrediction.failure_probability || 0
                          ) * 100
                        }
                      />

                      <div
                        className={`result-status ${
                          Number(latestPrediction.prediction) === 1
                            ? "failure-status"
                            : "normal-status"
                        }`}
                      >
                        {Number(latestPrediction.prediction) === 1 ? (
                          <AlertTriangle size={23} />
                        ) : (
                          <CheckCircle2 size={23} />
                        )}

                        <div>
                          <h3>{latestPrediction.status}</h3>
                          <span>Latest assessment result</span>
                        </div>
                      </div>

                      <div className="settings-list">

                        <div>
                          <span>Failure probability</span>
                          <strong>
                            {(
                              Number(
                                latestPrediction.failure_probability || 0
                              ) * 100
                            ).toFixed(2)}%
                          </strong>
                        </div>

                        <div>
                          <span>Machine type</span>
                          <strong>
                            Type {latestPrediction.machine_type}
                          </strong>
                        </div>

                        <div>
                          <span>Prediction ID</span>
                          <strong>#{latestPrediction.id}</strong>
                        </div>

                      </div>
                    </>
                  ) : (
                    <div className="empty-state">
                      <Gauge size={35} />
                      <h3>No assessment available</h3>
                      <p>
                        Your latest machine assessment will appear here.
                      </p>
                    </div>
                  )}

                </div>

              </div>


              {/* RECENT PREDICTIONS */}

              <div className="panel">

                <div className="panel-heading">
                  <div>
                    <h2>Recent predictions</h2>
                    <p>Your latest machine assessments</p>
                  </div>

                  <button
                    className="text-button"
                    onClick={() => setActivePage("Predictions")}
                  >
                    View all <ArrowUpRight size={15} />
                  </button>
                </div>

                {historyLoading ? (
                  <div className="loading-state">
                    <Loader2 size={22} className="spin" />
                    Loading predictions...
                  </div>
                ) : history.length > 0 ? (
                  <div className="table-wrapper">

                    <table>
                      <thead>
                        <tr>
                          <th>ID</th>
                          <th>Machine type</th>
                          <th>Failure probability</th>
                          <th>Status</th>
                          <th>Date</th>
                        </tr>
                      </thead>

                      <tbody>
                        {history.slice(0, 5).map((item) => (
                          <tr key={item.id}>
                            <td>#{item.id}</td>
                            <td>Type {item.machine_type}</td>
                            <td>
                              {(
                                Number(item.failure_probability || 0) * 100
                              ).toFixed(2)}%
                            </td>

                            <td>
                              <span
                                className={`status-badge ${
                                  Number(item.prediction) === 1
                                    ? "badge-danger"
                                    : "badge-success"
                                }`}
                              >
                                {item.status}
                              </span>
                            </td>

                            <td>
                              {new Date(
                                item.created_at
                              ).toLocaleDateString()}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>

                  </div>
                ) : (
                  <div className="empty-state">
                    <FileText size={32} />
                    <h3>No recent predictions</h3>
                    <p>
                      Your prediction history will appear here.
                    </p>
                  </div>
                )}

              </div>


              <div style={{ marginTop: 20 }}>
                <button
                  className="predict-button"
                  onClick={() => setActivePage("Predictions")}
                >
                  <Activity size={17} />
                  Run a new machine assessment
                </button>
              </div>

            </>
          )}


          {/* ==========================================
              PREDICTIONS
          ========================================== */}

          {activePage === "Predictions" && (
            <>

              <div className="dashboard-grid">

                {/* INPUT FORM */}

                <div className="panel">

                  <div className="panel-heading">
                    <div>
                      <h2>Machine parameters</h2>
                      <p>Enter the operating conditions below</p>
                    </div>

                    <Cpu size={21} color="#60a5fa" />
                  </div>

                  <form onSubmit={handlePrediction}>

                    <div className="form-grid">

                      <div className="form-group">
                        <label htmlFor="air_temperature">
                          Air temperature (K)
                        </label>

                        <input
                          id="air_temperature"
                          type="number"
                          name="air_temperature"
                          value={form.air_temperature}
                          onChange={handleInputChange}
                          min="250"
                          max="350"
                          step="0.1"
                          required
                        />
                      </div>

                      <div className="form-group">
                        <label htmlFor="process_temperature">
                          Process temperature (K)
                        </label>

                        <input
                          id="process_temperature"
                          type="number"
                          name="process_temperature"
                          value={form.process_temperature}
                          onChange={handleInputChange}
                          min="250"
                          max="400"
                          step="0.1"
                          required
                        />
                      </div>

                      <div className="form-group">
                        <label htmlFor="rotational_speed">
                          Rotational speed (rpm)
                        </label>

                        <input
                          id="rotational_speed"
                          type="number"
                          name="rotational_speed"
                          value={form.rotational_speed}
                          onChange={handleInputChange}
                          min="1"
                          max="10000"
                          required
                        />
                      </div>

                      <div className="form-group">
                        <label htmlFor="torque">Torque (Nm)</label>

                        <input
                          id="torque"
                          type="number"
                          name="torque"
                          value={form.torque}
                          onChange={handleInputChange}
                          min="0"
                          max="500"
                          step="0.1"
                          required
                        />
                      </div>

                      <div className="form-group">
                        <label htmlFor="tool_wear">Tool wear (min)</label>

                        <input
                          id="tool_wear"
                          type="number"
                          name="tool_wear"
                          value={form.tool_wear}
                          onChange={handleInputChange}
                          min="0"
                          max="1000"
                          required
                        />
                      </div>

                      <div className="form-group">
                        <label htmlFor="machine_type">Machine type</label>

                        <select
                          id="machine_type"
                          name="machine_type"
                          value={form.machine_type}
                          onChange={handleInputChange}
                          required
                        >
                          <option value="L">Type L</option>
                          <option value="M">Type M</option>
                          <option value="H">Type H</option>
                        </select>
                      </div>

                    </div>

                    {error && (
                      <div className="error-message" role="alert">
                        <AlertTriangle size={17} />
                        {error}
                      </div>
                    )}

                    <button
                      type="submit"
                      className="predict-button"
                      disabled={loading}
                    >
                      {loading ? (
                        <>
                          <Loader2 size={18} className="spin" />
                          Analysing machine...
                        </>
                      ) : (
                        <>
                          <Activity size={18} />
                          Run prediction
                        </>
                      )}
                    </button>

                  </form>

                </div>


                {/* RESULT PANEL */}

                <div className="panel">

                  <div className="panel-heading">
                    <div>
                      <h2>Assessment result</h2>
                      <p>AI predictive maintenance output</p>
                    </div>

                    <Gauge size={21} color="#60a5fa" />
                  </div>

                  {result ? (
                    <>
                      <div
                        className={`result-status ${
                          Number(result.prediction) === 1
                            ? "failure-status"
                            : "normal-status"
                        }`}
                      >
                        {Number(result.prediction) === 1 ? (
                          <AlertTriangle size={25} />
                        ) : (
                          <CheckCircle2 size={25} />
                        )}

                        <div>
                          <h3>{result.status}</h3>
                          <span>
                            Assessment completed successfully
                          </span>
                        </div>
                      </div>

                      <div className="health-gauge">

                        <div className="gauge-header">
                          <h3>Failure probability</h3>
                          <Gauge size={18} />
                        </div>

                        <div style={{ marginTop: 20 }}>
                          <div
                            style={{
                              fontSize: 35,
                              fontWeight: 800,
                            }}
                          >
                            {Number(
                              result.failure_probability_percent ??
                              Number(result.failure_probability || 0) * 100
                            ).toFixed(2)}%
                          </div>
                        </div>

                        <div
                          style={{
                            height: 9,
                            background: "#26354b",
                            borderRadius: 20,
                            overflow: "hidden",
                            marginTop: 18,
                          }}
                        >
                          <div
                            style={{
                              height: "100%",
                              width: `${Math.max(
                                0,
                                Math.min(
                                  100,
                                  Number(
                                    result.failure_probability_percent ??
                                    Number(result.failure_probability || 0) * 100
                                  )
                                )
                              )}%`,
                              background:
                                Number(result.prediction) === 1
                                  ? "#ef4444"
                                  : "#22c55e",
                              borderRadius: 20,
                            }}
                          />
                        </div>

                      </div>

                      <div className="settings-list">

                        <div>
                          <span>Decision threshold</span>
                          <strong>
                            {(Number(result.threshold) * 100).toFixed(0)}%
                          </strong>
                        </div>

                        <div>
                          <span>Prediction ID</span>
                          <strong>#{result.id}</strong>
                        </div>

                      </div>

                      <div className="recommendation-box">

                        <div className="recommendation-heading">
                          <Wrench size={17} />
                          <strong>Maintenance recommendation</strong>
                        </div>

                        <p>{result.recommendation}</p>

                      </div>

                      <button
                        className="predict-button"
                        onClick={() =>
                          downloadReport(
                            `/reports/predictions/${result.id}/pdf`,
                            `MotorGuard_Assessment_${result.id}.pdf`
                          )
                        }
                        disabled={reportLoading}
                      >
                        {reportLoading ? (
                          <Loader2 size={17} className="spin" />
                        ) : (
                          <Download size={17} />
                        )}
                        Download assessment report
                      </button>

                    </>
                  ) : (
                    <div className="empty-state">
                      <Gauge size={42} />
                      <h3>Awaiting assessment</h3>
                      <p>
                        Submit machine parameters to see the AI prediction
                        result here.
                      </p>
                    </div>
                  )}

                  {reportError && (
                    <div className="error-message">
                      {reportError}
                    </div>
                  )}

                </div>

              </div>


              {/* PREDICTION HISTORY */}

              <div className="panel history-panel">

                <div className="panel-heading">
                  <div>
                    <h2>Prediction history</h2>
                    <p>All your saved machine assessments</p>
                  </div>

                  <div className="search-box">
                    <Search size={16} />

                    <input
                      type="text"
                      placeholder="Search history..."
                      value={searchTerm}
                      onChange={(event) =>
                        setSearchTerm(event.target.value)
                      }
                    />
                  </div>
                </div>

                {historyLoading ? (
                  <div className="loading-state">
                    <Loader2 size={22} className="spin" />
                    Loading history...
                  </div>
                ) : filteredHistory.length > 0 ? (
                  <div className="table-wrapper">

                    <table>
                      <thead>
                        <tr>
                          <th>ID</th>
                          <th>Machine type</th>
                          <th>Failure probability</th>
                          <th>Status</th>
                          <th>Date</th>
                        </tr>
                      </thead>

                      <tbody>
                        {filteredHistory.map((item) => (
                          <tr key={item.id}>
                            <td>#{item.id}</td>
                            <td>Type {item.machine_type}</td>

                            <td>
                              {(
                                Number(item.failure_probability || 0) * 100
                              ).toFixed(2)}%
                            </td>

                            <td>
                              <span
                                className={`status-badge ${
                                  Number(item.prediction) === 1
                                    ? "badge-danger"
                                    : "badge-success"
                                }`}
                              >
                                {item.status}
                              </span>
                            </td>

                            <td>
                              {new Date(
                                item.created_at
                              ).toLocaleString()}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>

                  </div>
                ) : (
                  <div className="empty-state">
                    <FileText size={30} />
                    <h3>No matching assessments</h3>
                    <p>
                      Try another search or run a new prediction.
                    </p>
                  </div>
                )}

              </div>

            </>
          )}


          {/* ==========================================
              ANALYTICS
          ========================================== */}

          {activePage === "Analytics" && (
            <>

              <div className="stats-grid">

                <StatCard
                  title="Total assessments"
                  value={totalPredictions}
                  description="All recorded predictions"
                  icon={Activity}
                />

                <StatCard
                  title="Potential failures"
                  value={failureCount}
                  description="Predictions classified as failures"
                  icon={AlertTriangle}
                />

                <StatCard
                  title="Normal assessments"
                  value={normalCount}
                  description="Predictions classified as normal"
                  icon={CheckCircle2}
                />

                <StatCard
                  title="Average failure risk"
                  value={`${(averageRisk * 100).toFixed(2)}%`}
                  description="Average predicted probability"
                  icon={Gauge}
                />

              </div>


              <div className="panel chart-panel">

                <div className="panel-heading">
                  <div>
                    <h2>Failure probability analysis</h2>
                    <p>
                      Risk distribution across your recent assessments
                    </p>
                  </div>

                  <Activity size={20} color="#60a5fa" />
                </div>

                {chartData.length > 0 ? (
                  <div className="chart-container">

                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={chartData}>

                        <CartesianGrid
                          strokeDasharray="3 3"
                          vertical={false}
                        />

                        <XAxis dataKey="name" />
                        <YAxis domain={[0, 100]} unit="%" />

                        <Tooltip
                          formatter={(value) => [
                            `${value}%`,
                            "Failure risk",
                          ]}
                        />

                        <Bar
                          dataKey="risk"
                          fill="#3b82f6"
                          radius={[5, 5, 0, 0]}
                        />

                      </BarChart>
                    </ResponsiveContainer>

                  </div>
                ) : (
                  <div className="empty-state">
                    <Activity size={34} />
                    <h3>No analytics available</h3>
                    <p>
                      Complete a machine assessment to generate analytics.
                    </p>
                  </div>
                )}

              </div>


              <div className="panel">

                <div className="panel-heading">
                  <div>
                    <h2>Assessment summary</h2>
                    <p>
                      Your personal machine monitoring statistics
                    </p>
                  </div>
                </div>

                <div className="settings-list">

                  <div>
                    <span>Potential failure rate</span>
                    <strong>
                      {totalPredictions > 0
                        ? (
                            (failureCount / totalPredictions) * 100
                          ).toFixed(2)
                        : "0.00"}%
                    </strong>
                  </div>

                  <div>
                    <span>Normal operation rate</span>
                    <strong>
                      {totalPredictions > 0
                        ? (
                            (normalCount / totalPredictions) * 100
                          ).toFixed(2)
                        : "0.00"}%
                    </strong>
                  </div>

                  <div>
                    <span>Average failure probability</span>
                    <strong>
                      {(averageRisk * 100).toFixed(2)}%
                    </strong>
                  </div>

                  <div>
                    <span>Decision threshold</span>
                    <strong>55%</strong>
                  </div>

                </div>

              </div>

            </>
          )}


          {/* ==========================================
              REPORTS
          ========================================== */}

          {activePage === "Reports" && (
            <>

              <div className="stats-grid">

                <StatCard
                  title="Available reports"
                  value={totalPredictions}
                  description="Saved machine assessments"
                  icon={FileText}
                />

                <StatCard
                  title="Failure assessments"
                  value={failureCount}
                  description="Potential failure reports"
                  icon={AlertTriangle}
                />

                <StatCard
                  title="Normal assessments"
                  value={normalCount}
                  description="Normal operation reports"
                  icon={CheckCircle2}
                />

                <StatCard
                  title="Average risk"
                  value={`${(averageRisk * 100).toFixed(2)}%`}
                  description="Across saved assessments"
                  icon={Gauge}
                />

              </div>


              <div className="panel report-panel">

                <div className="panel-heading">
                  <div>
                    <h2>Historical report</h2>
                    <p>
                      Download a PDF containing your assessment history.
                    </p>
                  </div>

                  <FileText size={24} color="#60a5fa" />
                </div>

                <button
                  className="predict-button"
                  onClick={() =>
                    downloadReport(
                      "/reports/history/pdf",
                      "MotorGuard_Historical_Report.pdf"
                    )
                  }
                  disabled={reportLoading || totalPredictions === 0}
                >
                  {reportLoading ? (
                    <Loader2 size={17} className="spin" />
                  ) : (
                    <Download size={17} />
                  )}

                  Download historical PDF
                </button>

                {totalPredictions === 0 && (
                  <p
                    style={{
                      color: "#94a3b8",
                      fontSize: 11,
                      marginTop: 12,
                    }}
                  >
                    Complete an assessment before downloading a historical report.
                  </p>
                )}

                {reportError && (
                  <div className="error-message">
                    {reportError}
                  </div>
                )}

              </div>


              <div className="panel history-panel">

                <div className="panel-heading">
                  <div>
                    <h2>Individual assessment reports</h2>
                    <p>
                      Download a PDF for a particular prediction.
                    </p>
                  </div>
                </div>

                {history.length > 0 ? (
                  <div className="table-wrapper">

                    <table>
                      <thead>
                        <tr>
                          <th>Prediction ID</th>
                          <th>Machine type</th>
                          <th>Result</th>
                          <th>Failure probability</th>
                          <th>Report</th>
                        </tr>
                      </thead>

                      <tbody>
                        {history.map((item) => (
                          <tr key={item.id}>
                            <td>#{item.id}</td>
                            <td>Type {item.machine_type}</td>

                            <td>
                              <span
                                className={`status-badge ${
                                  Number(item.prediction) === 1
                                    ? "badge-danger"
                                    : "badge-success"
                                }`}
                              >
                                {item.status}
                              </span>
                            </td>

                            <td>
                              {(
                                Number(item.failure_probability || 0) * 100
                              ).toFixed(2)}%
                            </td>

                            <td>
                              <button
                                className="icon-button"
                                title="Download PDF"
                                onClick={() =>
                                  downloadReport(
                                    `/reports/predictions/${item.id}/pdf`,
                                    `MotorGuard_Assessment_${item.id}.pdf`
                                  )
                                }
                                disabled={reportLoading}
                              >
                                <Download size={17} />
                              </button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>

                  </div>
                ) : (
                  <div className="empty-state">
                    <FileText size={32} />
                    <h3>No reports available</h3>
                    <p>
                      Your individual assessment reports will appear here.
                    </p>
                  </div>
                )}

              </div>

            </>
          )}


          {/* ==========================================
              SETTINGS
          ========================================== */}

          {activePage === "Settings" && (
            <>

              <div className="panel settings-panel">

                <div className="panel-heading">
                  <div>
                    <h2>Account information</h2>
                    <p>
                      Your authenticated MotorGuard account
                    </p>
                  </div>

                  <User size={22} color="#60a5fa" />
                </div>

                <div className="settings-list">

                  <div>
                    <span>Email address</span>
                    <strong>{currentUser?.email}</strong>
                  </div>

                  <div>
                    <span>Account ID</span>
                    <strong>{currentUser?.user_id}</strong>
                  </div>

                  <div>
                    <span>Authentication</span>
                    <strong>Firebase Authentication</strong>
                  </div>

                  <div>
                    <span>Session status</span>
                    <strong>Active</strong>
                  </div>

                </div>

              </div>


              <div className="panel settings-panel">

                <div className="panel-heading">
                  <div>
                    <h2>System information</h2>
                    <p>
                      MotorGuard application configuration
                    </p>
                  </div>

                  <Settings size={22} color="#60a5fa" />
                </div>

                <div className="settings-list">

                  <div>
                    <span>AI model</span>
                    <strong>XGBoost</strong>
                  </div>

                  <div>
                    <span>Decision threshold</span>
                    <strong>55%</strong>
                  </div>

                  <div>
                    <span>Backend framework</span>
                    <strong>FastAPI</strong>
                  </div>

                  <div>
                    <span>Database</span>
                    <strong>Firebase Realtime Database</strong>
                  </div>

                  <div>
                    <span>Frontend framework</span>
                    <strong>React + Vite</strong>
                  </div>

                </div>

              </div>


              <div className="panel settings-panel">

                <div className="panel-heading">
                  <div>
                    <h2>Account session</h2>
                    <p>
                      End your current MotorGuard session.
                    </p>
                  </div>

                  <LogOut size={22} color="#60a5fa" />
                </div>

                <button
                  className="predict-button"
                  style={{
                    background: "linear-gradient(110deg, #991b1b, #7f1d1d)",
                    borderColor: "#b91c1c",
                    maxWidth: 250,
                  }}
                  onClick={handleLogout}
                >
                  <LogOut size={17} />
                  Log out
                </button>

              </div>

            </>
          )}

        </section>


        {/* FOOTER */}

        <footer className="app-footer">
          <span>MotorGuard AI Predictive Maintenance</span>
          <span>Powered by XGBoost and FastAPI</span>
        </footer>

      </main>

    </div>
  );
}

export default App;
