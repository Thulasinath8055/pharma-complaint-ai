/**
 * Chat Slice — manages the right-side AI assistant state.
 * Handles messages, loading states, and file upload progress.
 */

import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { sendChat, uploadDocument } from '../services/api';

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

const normalizeCurrentComplaint = (currentComplaint) => {
  if (!currentComplaint) return null;

  const normalized = { ...currentComplaint };
  const dateFields = ['manufacturing_date', 'expiry_date', 'complaint_date'];

  dateFields.forEach((field) => {
    const value = normalized[field];
    if (value === '') {
      normalized[field] = null;
    }
  });

  return normalized;
};

const initialState = {
  messages: [
    {
      role: 'assistant',
      content: 'Upload a complaint document or paste text above. I will automatically extract the details and populate the form for you.',
    },
  ],
  loading: false,      // AI is thinking / processing
  uploading: false,  // File is uploading
  uploadProgress: 0, // 0 to 100
  error: null,
};

// ==================== ASYNC THUNK: SEND MESSAGE ====================
export const sendMessage = createAsyncThunk(
  'chat/sendMessage',
  async ({ message, complaintId, currentComplaint }, { rejectWithValue }) => {
    try {
      const response = await sendChat({
        message,
        complaint_id: complaintId,
        current_complaint: normalizeCurrentComplaint(currentComplaint),
      });
      return response.data;
    } catch (error) {
      return rejectWithValue(formatApiError(error));
    }
  }
);

// ==================== ASYNC THUNK: UPLOAD FILE ====================
export const uploadFile = createAsyncThunk(
  'chat/uploadFile',
  async (file, { rejectWithValue }) => {
    try {
      const response = await uploadDocument(file);
      return response.data;
    } catch (error) {
      return rejectWithValue(formatApiError(error));
    }
  }
);

const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    // Add a user message to the chat history immediately (optimistic UI)
    addUserMessage: (state, action) => {
      state.messages.push({
        role: 'user',
        content: action.payload,
      });
    },
    
    // Reset chat to initial welcome message
    clearChat: (state) => {
      state.messages = initialState.messages;
      state.error = null;
    },
    
    // Manual progress update (used during drag-and-drop simulation)
    setUploadProgress: (state, action) => {
      state.uploadProgress = action.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      // --- SEND MESSAGE ---
      .addCase(sendMessage.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(sendMessage.fulfilled, (state, action) => {
        state.loading = false;
        state.messages.push({
          role: 'assistant',
          content: action.payload.reply,
        });
      })
      .addCase(sendMessage.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
        state.messages.push({
          role: 'assistant',
          content: `❌ Error: ${action.payload}`,
        });
      })
      
      // --- UPLOAD FILE ---
      .addCase(uploadFile.pending, (state) => {
        state.uploading = true;
        state.uploadProgress = 10;  // Start progress
        state.error = null;
      })
      .addCase(uploadFile.fulfilled, (state, action) => {
        state.uploading = false;
        state.uploadProgress = 100;  // Complete
        state.messages.push({
          role: 'assistant',
          content: action.payload.reply,
        });
      })
      .addCase(uploadFile.rejected, (state, action) => {
        state.uploading = false;
        state.uploadProgress = 0;
        state.error = action.payload;
        state.messages.push({
          role: 'assistant',
          content: `❌ Upload failed: ${action.payload}`,
        });
      });
  },
});

export const { addUserMessage, clearChat, setUploadProgress } = chatSlice.actions;
export default chatSlice.reducer;
