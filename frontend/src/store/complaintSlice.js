/**
 * Complaint Slice — manages the entire left-side form state.
 * Redux Toolkit uses "slices": one object that contains state, reducers, and actions.
 */

import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { createComplaint, updateComplaint } from '../services/api';

const formatApiError = (error) => {
  const detail = error.response?.data?.detail;

  if (typeof detail === 'string') {
    return detail;
  }

  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        if (typeof item === 'string') return item;
        if (item && typeof item === 'object') {
          const location = Array.isArray(item.loc) ? item.loc.join('.') : '';
          const message = item.msg || item.message || JSON.stringify(item);
          return location ? `${location}: ${message}` : message;
        }
        return String(item);
      })
      .join(', ');
  }

  if (detail && typeof detail === 'object') {
    return detail.message || detail.error || JSON.stringify(detail);
  }

  return error.message || 'Request failed';
};

// ==================== INITIAL STATE ====================
const initialState = {
  data: {
    id: null,
    status: 'Pending Triage',
    complaint_source: '',
    customer_name: '',
    product_name: '',
    product_strength: '',
    batch_lot_number: '',
    manufacturing_date: '',
    expiry_date: '',
    quantity_affected: '',
    quantity_unit: 'kg',
    complaint_type: '',
    complaint_date: '',
    detailed_description: '',
    initial_severity: '',
    priority: '',
    ai_severity_classification: '',
    ai_suggested_action: '',
    ai_risk_summary: '',
    ai_confidence_score: null,
  },
  loading: false,    // For initial data fetch
  saving: false,     // For save button spinner
  error: null,
};

// ==================== ASYNC THUNK: SAVE ====================
export const saveComplaint = createAsyncThunk(
  'complaint/saveComplaint',
  async (_, { getState, rejectWithValue }) => {
    try {
      const { complaint } = getState();
      const payload = complaint.data;
      
      if (payload.id) {
        // UPDATE existing complaint
        const response = await updateComplaint(payload.id, payload);
        return response.data;
      } else {
        // CREATE new complaint
        const response = await createComplaint(payload);
        return response.data;
      }
    } catch (error) {
      return rejectWithValue(formatApiError(error));
    }
  }
);

// ==================== SLICE DEFINITION ====================
const complaintSlice = createSlice({
  name: 'complaint',
  initialState,
  reducers: {
    /**
     * updateField: Updates a single form field.
     * Called on every keystroke in an input.
     */
    updateField: (state, action) => {
      const { field, value } = action.payload;
      state.data[field] = value;
    },
    
    /**
     * populateFromAI: Merges AI-extracted data into the form.
     * This is the MAGIC — when the AI returns structured data,
     * this reducer updates every field automatically.
     */
    populateFromAI: (state, action) => {
      const extracted = action.payload;
      
      // Only overwrite fields that the AI actually provided
      Object.keys(extracted).forEach((key) => {
        if (extracted[key] !== null && extracted[key] !== undefined) {
          state.data[key] = extracted[key];
        }
      });
      
      // If the backend assigned an ID, store it
      if (extracted.id || extracted.complaint_id) {
        state.data.id = extracted.id || extracted.complaint_id;
      }
    },
    
    /**
     * resetForm: Clears everything back to initial state.
     */
    resetForm: () => initialState,
  },
  extraReducers: (builder) => {
    // Handle the async saveComplaint lifecycle
    builder
      .addCase(saveComplaint.pending, (state) => {
        state.saving = true;
        state.error = null;
      })
      .addCase(saveComplaint.fulfilled, (state, action) => {
        state.saving = false;
        // Merge server response (includes id, timestamps, etc.)
        state.data = { ...state.data, ...action.payload };
      })
      .addCase(saveComplaint.rejected, (state, action) => {
        state.saving = false;
        state.error = action.payload;
      });
  },
});

// Export actions for use in components
export const { updateField, populateFromAI, resetForm } = complaintSlice.actions;

// Export reducer for store registration
export default complaintSlice.reducer;
