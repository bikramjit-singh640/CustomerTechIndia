import { IntentTypes } from "./intents";

export function mviReducer(state, action) {
  switch (action.type) {
    case IntentTypes.NAVIGATE:
      return {
        ...state,
        ui: { ...state.ui, activeScreen: action.payload, commandOpen: false },
      };

    case IntentTypes.SET_THEME:
      return {
        ...state,
        ui: { ...state.ui, theme: action.payload },
      };

    case IntentTypes.TOGGLE_COMMAND:
      return {
        ...state,
        ui: { ...state.ui, commandOpen: action.payload ?? !state.ui.commandOpen },
      };

    case IntentTypes.SET_LOADING:
      return {
        ...state,
        ui: { ...state.ui, loading: action.payload },
      };

    case IntentTypes.BOOTSTRAP_SUCCESS:
      return {
        ...state,
        health: action.payload.health,
        analytics: action.payload.analytics,
        cohorts: action.payload.cohorts,
        watchlist: action.payload.watchlist,
        simulator: {
          ...state.simulator,
          sampleProfiles: action.payload.sampleProfiles,
        },
        campaigns: {
          ...state.campaigns,
          items: action.payload.campaigns,
        },
        ops: {
          status: action.payload.opsStatus,
          predictions: action.payload.predictions,
        },
      };

    case IntentTypes.SET_DIRECTORY_FILTERS:
      return {
        ...state,
        directory: {
          ...state.directory,
          offset: 0,
          filters: { ...state.directory.filters, ...action.payload },
        },
      };

    case IntentTypes.SET_DIRECTORY_OFFSET:
      return {
        ...state,
        directory: { ...state.directory, offset: action.payload },
      };

    case IntentTypes.DIRECTORY_LOADED:
      return {
        ...state,
        directory: {
          ...state.directory,
          rows: action.payload.customers,
          totalMatching: action.payload.total_matching,
        },
      };

    case IntentTypes.DRAWER_OPENED:
      return {
        ...state,
        ui: { ...state.ui, drawerCustomer: action.payload },
      };

    case IntentTypes.DRAWER_CLOSED:
      return {
        ...state,
        ui: { ...state.ui, drawerCustomer: null },
      };

    case IntentTypes.SIM_FORM_CHANGED:
      return {
        ...state,
        simulator: {
          ...state.simulator,
          form: { ...state.simulator.form, [action.payload.field]: action.payload.value },
        },
      };

    case IntentTypes.SIM_FORM_REPLACED:
      return {
        ...state,
        simulator: {
          ...state.simulator,
          form: { ...action.payload },
          error: null,
        },
      };

    case IntentTypes.SIM_PREDICTION_SUCCESS:
      return {
        ...state,
        simulator: { ...state.simulator, result: action.payload, error: null },
      };

    case IntentTypes.SIM_PREDICTION_ERROR:
      return {
        ...state,
        simulator: { ...state.simulator, error: action.payload },
      };

    case IntentTypes.BATCH_SUCCESS:
      return {
        ...state,
        batch: { data: action.payload, error: null },
      };

    case IntentTypes.BATCH_ERROR:
      return {
        ...state,
        batch: { ...state.batch, error: action.payload },
      };

    case IntentTypes.CAMPAIGN_FILTER_CHANGED:
      return {
        ...state,
        campaigns: { ...state.campaigns, statusFilter: action.payload },
      };

    case IntentTypes.CAMPAIGNS_LOADED:
      return {
        ...state,
        campaigns: { ...state.campaigns, items: action.payload },
      };

    case IntentTypes.OPS_LOADED:
      return {
        ...state,
        ops: {
          status: action.payload.opsStatus,
          predictions: action.payload.predictions,
        },
      };

    case IntentTypes.TOAST_PUSH:
      return {
        ...state,
        ui: {
          ...state.ui,
          toasts: [...state.ui.toasts, action.payload].slice(-3),
        },
      };

    case IntentTypes.TOAST_REMOVE:
      return {
        ...state,
        ui: {
          ...state.ui,
          toasts: state.ui.toasts.filter((t) => t.id !== action.payload),
        },
      };

    default:
      return state;
  }
}
