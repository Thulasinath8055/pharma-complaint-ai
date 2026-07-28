/**
 * AIAssistant Component — Right Panel.
 * Handles:
 * - Drag & drop file upload
 * - Text paste input
 * - Extraction progress display
 * - Chat history
 * - Message input
 * 
 * CRITICAL: When the AI returns extracted_complaint data,
 * this component dispatches populateFromAI to update the left form.
 */

import { useState, useCallback } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { sendMessage, uploadFile, addUserMessage } from '../store/chatSlice';
import { populateFromAI } from '../store/complaintSlice';

export default function AIAssistant() {
  const dispatch = useDispatch();
  const { messages, loading, uploading, uploadProgress } = useSelector((state) => state.chat);
  const complaintData = useSelector((state) => state.complaint.data);
  
  // Local state for inputs
  const [textInput, setTextInput] = useState('');
  const [chatInput, setChatInput] = useState('');
  const [dragActive, setDragActive] = useState(false);

  const hydrateComplaintFromResponse = useCallback((payload) => {
    if (!payload) return;

    // Prefer the saved complaint because it contains the merged server state
    // including IDs and AI-assessment fields.
    if (payload.saved_complaint) {
      dispatch(populateFromAI(payload.saved_complaint));
    } else if (payload.extracted_complaint) {
      dispatch(populateFromAI(payload.extracted_complaint));
    }

    if (payload.complaint_id) {
      dispatch(populateFromAI({ id: payload.complaint_id }));
    }
  }, [dispatch]);
  
  // ==================== DRAG & DROP HANDLERS ====================
  const handleFile = useCallback((file) => {
    // Validate file size (10MB)
    if (file.size > 10 * 1024 * 1024) {
      alert('File too large. Max size: 10MB');
      return;
    }
    
    dispatch(uploadFile(file)).then((result) => {
      hydrateComplaintFromResponse(result.payload);
    });
  }, [dispatch, hydrateComplaintFromResponse]);

  const handleDrag = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  }, []);
  
  const handleDrop = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  }, [handleFile]);
  
  // ==================== TEXT SUBMIT HANDLER ====================
  const handleTextSubmit = () => {
    if (!textInput.trim()) return;
    
    // Add to chat history
    dispatch(addUserMessage(textInput));
    
    // Send to AI
    dispatch(sendMessage({
      message: textInput,
      complaintId: complaintData.id,
      currentComplaint: complaintData.id ? complaintData : null,
    })).then((result) => {
      hydrateComplaintFromResponse(result.payload);
    });
    
    setTextInput('');
  };
  
  // ==================== CHAT MESSAGE HANDLER ====================
  const handleChatSubmit = () => {
    if (!chatInput.trim() || loading) return;
    
    dispatch(addUserMessage(chatInput));
    
    dispatch(sendMessage({
      message: chatInput,
      complaintId: complaintData.id,
      currentComplaint: complaintData.id ? complaintData : null,
    })).then((result) => {
      hydrateComplaintFromResponse(result.payload);
    });
    
    setChatInput('');
  };
  
  // ==================== FILE INPUT CHANGE ====================
  const handleFileInput = (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0]);
    }
  };
  
  return (
    <div className="ai-assistant">
      {/* HEADER */}
      <div className="ai-header">
        <div className="ai-title">
          <span className="ai-icon">✨</span>
          <h2>AI Complaint Intake Assistant</h2>
        </div>
        <span className="beta-badge">BETA</span>
      </div>
      
      {/* DRAG & DROP ZONE */}
      <div
        className={`drop-zone ${dragActive ? 'active' : ''}`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <input
          type="file"
          id="file-upload"
          className="file-input"
          accept=".pdf,.docx,.txt,.eml"
          onChange={handleFileInput}
        />
        <label htmlFor="file-upload" className="drop-label">
          <div className="upload-icon">☁️</div>
          <p>Drag &amp; drop complaint document here</p>
          <p className="click-browse">or <span>click to browse</span></p>
        </label>
      </div>
      
      {/* OR DIVIDER */}
      <div className="or-divider">
        <span>OR</span>
      </div>
      
      {/* PASTE TEXT AREA */}
      <div className="paste-section">
        <textarea
          rows={3}
          value={textInput}
          onChange={(e) => setTextInput(e.target.value)}
          placeholder="Paste Complaint Text / Email..."
        />
        <button
          className="btn-analyze"
          onClick={handleTextSubmit}
          disabled={!textInput.trim() || loading}
        >
          {loading ? 'Analyzing...' : 'Analyze Text'}
        </button>
      </div>
      
      {/* EXTRACTION PROGRESS */}
      {uploading && (
        <div className="progress-section">
          <p className="progress-label">EXTRACTION PROGRESS</p>
          <div className="progress-bar-bg">
            <div
              className="progress-bar-fill"
              style={{ width: `${uploadProgress}%` }}
            />
          </div>
          <div className="progress-meta">
            <span>{uploadProgress}%</span>
            <span>Analyzing document content and extracting key details...</span>
          </div>
        </div>
      )}
      
      {/* AI ASSISTANT CHAT AREA */}
      <div className="chat-container">
        <p className="chat-label">AI ASSISTANT</p>
        <div className="chat-messages">
          {messages.map((msg, idx) => (
            <div key={idx} className={`chat-bubble ${msg.role}`}>
              {msg.role === 'assistant' && <span className="chat-avatar">🤖</span>}
              <div className="chat-content">
                {msg.content.split('\n').map((line, i) => (
                  <p key={i}>{line}</p>
                ))}
              </div>
            </div>
          ))}
          {loading && (
            <div className="chat-bubble assistant loading">
              <span className="chat-avatar">🤖</span>
              <div className="chat-content">
                <span className="typing">Thinking...</span>
              </div>
            </div>
          )}
        </div>
      </div>
      
      {/* CHAT INPUT */}
      <div className="chat-input-area">
        <input
          type="text"
          value={chatInput}
          onChange={(e) => setChatInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleChatSubmit()}
          placeholder="Ask me anything about this complaint..."
          disabled={loading}
        />
        <button
          className="btn-send"
          onClick={handleChatSubmit}
          disabled={!chatInput.trim() || loading}
        >
          ➤
        </button>
      </div>
      
      <p className="disclaimer">
        AI responses may contain errors. Please verify information.
      </p>
    </div>
  );
}
