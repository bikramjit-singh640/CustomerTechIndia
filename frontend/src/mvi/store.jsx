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
            apiClient.getCustomers({ limit: 6, contract_type: "Month-to-Month", churned: 1 }),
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
          customer_id: customer.customer_id,
          contract_type: customer.contract_type,
          subscription_tier: customer.subscription_tier,
          payment_method: customer.payment_method,
          auto_renewal: customer.auto_renewal,
          region: customer.region,
          age_group: customer.age_group,
          tenure_months: customer.tenure_months,
          monthly_charges_inr: customer.monthly_charges_inr,
          support_tickets_90d: customer.support_tickets_90d,
          avg_weekly_logins: customer.avg_weekly_logins ?? 5.0,
          days_since_last_login: customer.days_since_last_login,
        },
      });
      dispatch({ type: IntentTypes.DRAWER_CLOSED });
      dispatch({ type: IntentTypes.NAVIGATE, payload: "simulator" });
      pushToast(`Loaded ${customer.customer_id} into Simulator`);
    },
    setSimField: (field, value) =>
      dispatch({ type: IntentTypes.SIM_FORM_CHANGED, payload: { field, value } }),
    replaceSimForm: (formObj) =>
      dispatch({ type: IntentTypes.SIM_FORM_REPLACED, payload: formObj }),
    submitPrediction: async (formPayload) => {
      try {
        const res = await apiClient.predictSingle(formPayload);
        dispatch({ type: IntentTypes.SIM_PREDICTION_SUCCESS, payload: res });
        pushToast(`Scored ${res.customer_id}: ${res.risk_tier} Risk (${res.churn_probability_pct}%)`);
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
