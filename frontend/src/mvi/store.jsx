import React, { createContext, useCallback, useContext, useEffect, useReducer } from "react";
import { apiClient } from "../services/apiClient";
import { IntentTypes } from "./intents";
import { mviReducer } from "./reducer";
import { initialModelState } from "./state";

const MviContext = createContext(null);

export function MviProvider({ children }) {
  const [model, dispatch] = useReducer(mviReducer, initialModelState);

  const pushToast = useCallback((message) => {
    const id = `${Date.now()}-${Math.random().toString(16).slice(2, 6)}`;
    dispatch({ type: IntentTypes.TOAST_PUSH, payload: { id, message } });
    setTimeout(() => dispatch({ type: IntentTypes.TOAST_REMOVE, payload: id }), 3200);
  }, []);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", model.ui.theme);
    localStorage.setItem("cti_theme", model.ui.theme);
  }, [model.ui.theme]);

  useEffect(() => {
    const onKeyDown = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        dispatch({ type: IntentTypes.TOGGLE_COMMAND });
      } else if (e.key === "Escape") {
        dispatch({ type: IntentTypes.TOGGLE_COMMAND, payload: false });
        dispatch({ type: IntentTypes.DRAWER_CLOSED });
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  const loadDirectory = useCallback(
    async (customFilters = null, customOffset = null) => {
      const filters = customFilters || model.directory.filters;
      const offset = customOffset !== null ? customOffset : model.directory.offset;
      const params = { limit: model.directory.limit, offset };
      Object.entries(filters).forEach(([k, v]) => {
        if (v !== "" && v !== null && v !== undefined) params[k] = v;
      });
      const res = await apiClient.getCustomers(params);
      dispatch({ type: IntentTypes.DIRECTORY_LOADED, payload: res });
    },
    [model.directory.filters, model.directory.limit, model.directory.offset]
  );

  const refreshOps = useCallback(async () => {
    const [opsStatus, predData] = await Promise.all([
      apiClient.getOpsStatus(),
      apiClient.getPredictions(15),
    ]);
    dispatch({
      type: IntentTypes.OPS_LOADED,
      payload: { opsStatus, predictions: predData.predictions },
    });
  }, []);

  const loadCampaigns = useCallback(
    async (statusOverride = null) => {
      const status = statusOverride !== null ? statusOverride : model.campaigns.statusFilter;
      const data = await apiClient.getCampaigns(status);
      dispatch({ type: IntentTypes.CAMPAIGNS_LOADED, payload: data.campaigns });
    },
    [model.campaigns.statusFilter]
  );

  useEffect(() => {
    async function bootstrap() {
      dispatch({ type: IntentTypes.SET_LOADING, payload: true });
      try {
        const [health, analytics, cohorts, watchRes, sampleRes, campRes, opsStatus, predRes] =
          await Promise.all([
            apiClient.getHealth(),
            apiClient.getAnalytics(),
            apiClient.getCohorts(),
            apiClient.getCustomers({ limit: 6, customer_segment: "Retail", churned: "Yes" }),
            apiClient.getCustomers({ limit: 60 }),
            apiClient.getCampaigns(""),
            apiClient.getOpsStatus(),
            apiClient.getPredictions(15),
          ]);
        dispatch({
          type: IntentTypes.BOOTSTRAP_SUCCESS,
          payload: {
            health,
            analytics,
            cohorts,
            watchlist: watchRes.customers,
            sampleProfiles: sampleRes.customers,
            campaigns: campRes.campaigns,
            opsStatus,
            predictions: predRes.predictions,
          },
        });
        const dirRes = await apiClient.getCustomers({ limit: 15, offset: 0 });
        dispatch({ type: IntentTypes.DIRECTORY_LOADED, payload: dirRes });
      } catch (err) {
        pushToast(`Bootstrap error: ${err.message}`);
      } finally {
        dispatch({ type: IntentTypes.SET_LOADING, payload: false });
      }
    }
    bootstrap();
  }, [pushToast]);

  const intents = {
    navigate: (screen) => {
      dispatch({ type: IntentTypes.NAVIGATE, payload: screen });
      if (screen === "cloudops") refreshOps();
      if (screen === "campaigns") loadCampaigns();
      if (screen === "customers") loadDirectory();
    },
    toggleTheme: () => {
      const next = model.ui.theme === "obsidian" ? "daylight" : "obsidian";
      dispatch({ type: IntentTypes.SET_THEME, payload: next });
      pushToast(`Switched to ${next === "obsidian" ? "Obsidian Midnight" : "Daylight Slate"} theme`);
    },
    toggleCommand: (val) => dispatch({ type: IntentTypes.TOGGLE_COMMAND, payload: val }),
    updateDirectoryFilter: async (patch) => {
      const nextFilters = { ...model.directory.filters, ...patch };
      dispatch({ type: IntentTypes.SET_DIRECTORY_FILTERS, payload: patch });
      await loadDirectory(nextFilters, 0);
    },
    paginateDirectory: async (nextOffset) => {
      dispatch({ type: IntentTypes.SET_DIRECTORY_OFFSET, payload: nextOffset });
      await loadDirectory(null, nextOffset);
    },
    openCustomerDrawer: async (customerId) => {
      const detail = await apiClient.getCustomerDetail(customerId);
      dispatch({ type: IntentTypes.DRAWER_OPENED, payload: detail });
    },
    closeCustomerDrawer: () => dispatch({ type: IntentTypes.DRAWER_CLOSED }),
    loadIntoSimulator: (customer) => {
      dispatch({
        type: IntentTypes.SIM_FORM_REPLACED,
        payload: {
          Customer_ID: customer.Customer_ID,
          Age_Group: customer.Age_Group,
          Region: customer.Region,
          Customer_Segment: customer.Customer_Segment,
          Tenure_Months: customer.Tenure_Months,
          Monthly_Spend_INR: customer.Monthly_Spend_INR,
          Transactions_90D: customer.Transactions_90D,
          Support_Tickets_90D: customer.Support_Tickets_90D,
          Avg_Response_Hours: customer.Avg_Response_Hours ?? 12.0,
          Satisfaction_Score: customer.Satisfaction_Score ?? 3.0,
          App_Logins_30D: customer.App_Logins_30D,
          Days_Since_Last_Purchase: customer.Days_Since_Last_Purchase,
          Discount_Usage_Pct: customer.Discount_Usage_Pct ?? 20.0,
          Payment_Failures_90D: customer.Payment_Failures_90D,
        },
      });
      dispatch({ type: IntentTypes.DRAWER_CLOSED });
      dispatch({ type: IntentTypes.NAVIGATE, payload: "simulator" });
      pushToast(`Loaded ${customer.Customer_ID} into Simulator`);
    },
    setSimField: (field, value) =>
      dispatch({ type: IntentTypes.SIM_FORM_CHANGED, payload: { field, value } }),
    replaceSimForm: (formObj) =>
      dispatch({ type: IntentTypes.SIM_FORM_REPLACED, payload: formObj }),
    submitPrediction: async (formPayload) => {
      try {
        const res = await apiClient.predictSingle(formPayload);
        dispatch({ type: IntentTypes.SIM_PREDICTION_SUCCESS, payload: res });
        pushToast(`Scored ${res.Customer_ID}: ${res.risk_tier} Risk (${res.churn_probability_pct}%)`);
        refreshOps();
      } catch (err) {
        dispatch({ type: IntentTypes.SIM_PREDICTION_ERROR, payload: err.message });
      }
    },
    runSampleBatch: async () => {
      try {
        const cRes = await apiClient.getCustomers({ limit: 25, offset: 0 });
        const bRes = await apiClient.predictBatchJson(cRes.customers);
        dispatch({ type: IntentTypes.BATCH_SUCCESS, payload: bRes });
        pushToast(`Batch scored ${bRes.total_scored} accounts`);
      } catch (err) {
        dispatch({ type: IntentTypes.BATCH_ERROR, payload: err.message });
      }
    },
    uploadBatchCsv: async (file) => {
      try {
        const bRes = await apiClient.predictBatchCsv(file);
        dispatch({ type: IntentTypes.BATCH_SUCCESS, payload: bRes });
        pushToast(`CSV scored ${bRes.total_scored} rows`);
      } catch (err) {
        dispatch({ type: IntentTypes.BATCH_ERROR, payload: err.message });
      }
    },
    filterCampaigns: async (status) => {
      dispatch({ type: IntentTypes.CAMPAIGN_FILTER_CHANGED, payload: status });
      await loadCampaigns(status);
    },
    createCampaign: async (payload) => {
      await apiClient.createCampaign(payload);
      await loadCampaigns();
      pushToast(`Assigned retention playbook for ${payload.customer_id}`);
    },
    updateCampaignStatus: async (id, status) => {
      await apiClient.updateCampaignStatus(id, status);
      await loadCampaigns();
      pushToast(`Updated campaign #${id} -> ${status}`);
    },
    refreshOps,
    pushToast,
  };

  return <MviContext.Provider value={{ model, intents }}>{children}</MviContext.Provider>;
}

export function useMvi() {
  const ctx = useContext(MviContext);
  if (!ctx) throw new Error("useMvi must be used inside MviProvider");
  return ctx;
}
