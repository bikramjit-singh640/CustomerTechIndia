export const SCREEN_REGISTRY = [
  { key: "overview", num: "01", group: "Analytics & Intelligence", label: "Executive Overview", subtitle: "Unified churn KPIs, revenue exposure, and retention posture across 1,500 accounts" },
  { key: "customers", num: "02", group: "Analytics & Intelligence", label: "Customer Directory", subtitle: "Search, filter, inspect 360° profiles, and score all 1,500 SQLite accounts" },
  { key: "eda", num: "03", group: "Analytics & Intelligence", label: "EDA & Segments", subtitle: "Interactive churn segmentation across all Data Dictionary dimensions" },
  { key: "cohorts", num: "04", group: "Analytics & Intelligence", label: "Revenue & Cohorts", subtitle: "Tenure × Customer_Segment churn matrix and retention ROI impact simulator" },
  { key: "simulator", num: "05", group: "AI Prediction & Action", label: "Churn Risk Simulator", subtitle: "Real-time LogisticRegression inference, signals, and playbook trigger" },
  { key: "batch", num: "06", group: "AI Prediction & Action", label: "Batch CSV Scoring", subtitle: "Vectorised multi-account scoring and prioritised retention CSV export" },
  { key: "campaigns", num: "07", group: "AI Prediction & Action", label: "Retention Playbooks", subtitle: "Operational outreach workflow persisted in SQLite" },
  { key: "modellab", num: "08", group: "ML, Architecture & Cloud", label: "ML Model Lab", subtitle: "Candidate model benchmarks, confusion matrix, and FN/FP business cost" },
  { key: "architecture", num: "09", group: "ML, Architecture & Cloud", label: "Architecture & Data", subtitle: "3-tier system boundary diagram, Data Dictionary audit, and API catalog" },
  { key: "cloudops", num: "10", group: "ML, Architecture & Cloud", label: "Cloud Ops & Tests", subtitle: "Runtime environment, masked secrets, audit trail, and automated pytest log" },
  { key: "copyright", num: "11", group: "Governance & Ownership", label: "Copyright & Credits", subtitle: "Authorship, intellectual property notice, and academic declaration" },
];

export const DEFAULT_SIM_FORM = {
  Customer_ID: "CTI-10001",
  Age_Group: "26-35",
  Region: "North",
  Customer_Segment: "Retail",
  Tenure_Months: 4,
  Monthly_Spend_INR: 899,
  Transactions_90D: 2,
  Support_Tickets_90D: 4,
  Avg_Response_Hours: 28.5,
  Satisfaction_Score: 2,
  App_Logins_30D: 3,
  Days_Since_Last_Purchase: 42,
  Discount_Usage_Pct: 45,
  Payment_Failures_90D: 2,
};

export const initialModelState = {
  ui: {
    activeScreen: "overview",
    theme: localStorage.getItem("cti_theme") || "obsidian",
    commandOpen: false,
    drawerCustomer: null,
    toasts: [],
    loading: false,
    error: null,
  },
  health: null,
  analytics: null,
  cohorts: null,
  watchlist: [],
  directory: {
    rows: [],
    totalMatching: 0,
    offset: 0,
    limit: 15,
    filters: {
      search: "",
      customer_segment: "",
      region: "",
      age_group: "",
      churned: "",
    },
  },
  simulator: {
    sampleProfiles: [],
    form: { ...DEFAULT_SIM_FORM },
    result: null,
    error: null,
  },
  batch: {
    data: null,
    error: null,
  },
  campaigns: {
    items: [],
    statusFilter: "",
  },
  ops: {
    status: null,
    predictions: [],
  },
};
