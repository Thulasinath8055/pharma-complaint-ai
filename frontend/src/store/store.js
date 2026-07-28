/**
 * Redux Store Configuration.
 * Combines all slices into a single store.
 */

import { configureStore } from '@reduxjs/toolkit';
import complaintReducer from './complaintSlice';
import chatReducer from './chatSlice';

export const store = configureStore({
  reducer: {
    complaint: complaintReducer,
    chat: chatReducer,
  },
  // Redux Toolkit automatically adds Redux Thunk and enables Redux DevTools
});