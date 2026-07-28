/**
 * ComplaintForm Component — Left Panel.
 * Displays all complaint fields organized into sections.
 * Reads from Redux state and dispatches updates.
 */

import { useSelector, useDispatch } from 'react-redux';
import { updateField, saveComplaint, resetForm } from '../store/complaintSlice';

export default function ComplaintForm() {
  const dispatch = useDispatch();
  const { data, saving } = useSelector((state) => state.complaint);
  
  // Helper to handle input changes
  const handleChange = (field, value) => {
    dispatch(updateField({ field, value }));
  };
  
  return (
    <div className="complaint-form">
      {/* HEADER */}
      <div className="form-header">
        <div>
          <h1>Log Customer Complaint</h1>
          <p className="subtitle">API &amp; FDF Quality Assurance Module</p>
        </div>
        <span className="status-badge">{data.status}</span>
      </div>
      
      {/* SECTION 1: ORIGIN & CUSTOMER DETAILS */}
      <section className="form-section">
        <h3>1. Origin &amp; Customer Details</h3>
        <div className="form-row">
          <div className="form-group">
            <label>Complaint Source</label>
            <input
              type="text"
              value={data.complaint_source}
              onChange={(e) => handleChange('complaint_source', e.target.value)}
              placeholder="Awaiting AI extraction..."
            />
          </div>
          <div className="form-group">
            <label>Customer Name</label>
            <input
              type="text"
              value={data.customer_name}
              onChange={(e) => handleChange('customer_name', e.target.value)}
              placeholder="Awaiting AI extraction..."
            />
          </div>
        </div>
      </section>
      
      {/* SECTION 2: PRODUCT & BATCH IDENTIFICATION */}
      <section className="form-section">
        <h3>2. Product &amp; Batch Identification</h3>
        <div className="form-row">
          <div className="form-group">
            <label>Product Name</label>
            <input
              type="text"
              value={data.product_name}
              onChange={(e) => handleChange('product_name', e.target.value)}
              placeholder="Awaiting AI extraction..."
            />
          </div>
          <div className="form-group">
            <label>Product Strength/Grade</label>
            <input
              type="text"
              value={data.product_strength}
              onChange={(e) => handleChange('product_strength', e.target.value)}
              placeholder="Awaiting AI extraction..."
            />
          </div>
        </div>
        <div className="form-row">
          <div className="form-group">
            <label>Batch/Lot Number</label>
            <input
              type="text"
              value={data.batch_lot_number}
              onChange={(e) => handleChange('batch_lot_number', e.target.value)}
              placeholder="Awaiting AI extraction..."
            />
          </div>
          <div className="form-group">
            <label>Manufacturing Date</label>
            <input
              type="date"
              value={data.manufacturing_date}
              onChange={(e) => handleChange('manufacturing_date', e.target.value)}
            />
          </div>
        </div>
        <div className="form-row">
          <div className="form-group">
            <label>Expiry Date</label>
            <input
              type="date"
              value={data.expiry_date}
              onChange={(e) => handleChange('expiry_date', e.target.value)}
            />
          </div>
          <div className="form-group quantity-group">
            <label>Quantity Affected</label>
            <div className="quantity-input">
              <input
                type="number"
                value={data.quantity_affected}
                onChange={(e) => handleChange('quantity_affected', e.target.value)}
                placeholder="Awaiting AI extraction..."
              />
              <select
                value={data.quantity_unit}
                onChange={(e) => handleChange('quantity_unit', e.target.value)}
              >
                <option value="kg">kg</option>
                <option value="capsules">capsules</option>
                <option value="drums">drums</option>
                <option value="liters">liters</option>
                <option value="units">units</option>
              </select>
            </div>
          </div>
        </div>
      </section>
      
      {/* SECTION 3: COMPLAINT DETAILS */}
      <section className="form-section">
        <h3>3. Complaint Details</h3>
        <div className="form-row">
          <div className="form-group">
            <label>Complaint Type</label>
            <input
              type="text"
              value={data.complaint_type}
              onChange={(e) => handleChange('complaint_type', e.target.value)}
              placeholder="Awaiting AI extraction..."
            />
          </div>
          <div className="form-group">
            <label>Complaint Date</label>
            <input
              type="date"
              value={data.complaint_date}
              onChange={(e) => handleChange('complaint_date', e.target.value)}
            />
          </div>
        </div>
        <div className="form-group full-width">
          <label>Detailed Complaint Description</label>
          <textarea
            rows={4}
            value={data.detailed_description}
            onChange={(e) => handleChange('detailed_description', e.target.value)}
            placeholder="Awaiting AI extraction..."
          />
        </div>
      </section>
      
      {/* SECTION 4: INITIAL ASSESSMENT & PRIORITY */}
      <section className="form-section">
        <h3>4. Initial Assessment &amp; Priority</h3>
        <div className="form-row">
          <div className="form-group">
            <label>Initial Severity</label>
            <select
              value={data.initial_severity}
              onChange={(e) => handleChange('initial_severity', e.target.value)}
            >
              <option value="">Awaiting AI extraction...</option>
              <option value="Minor">Minor</option>
              <option value="Major">Major</option>
              <option value="Critical">Critical</option>
            </select>
          </div>
          <div className="form-group">
            <label>Priority</label>
            <select
              value={data.priority}
              onChange={(e) => handleChange('priority', e.target.value)}
            >
              <option value="">Awaiting AI extraction...</option>
              <option value="Low">Low</option>
              <option value="Medium">Medium</option>
              <option value="High">High</option>
              <option value="Urgent">Urgent</option>
            </select>
          </div>
        </div>
      </section>
      
      {/* AI CO-PILOT RISK ASSESSMENT (Read-only display) */}
      {(data.ai_severity_classification || data.ai_suggested_action) && (
        <section className="form-section ai-assessment">
          <h3>🤖 AI Co-Pilot Risk Assessment</h3>
          {data.ai_severity_classification && (
            <div className="form-group">
              <label>AI Severity Classification</label>
              <input type="text" value={data.ai_severity_classification} readOnly className="readonly" />
            </div>
          )}
          {data.ai_suggested_action && (
            <div className="form-group full-width">
              <label>AI Suggested Action</label>
              <textarea rows={2} value={data.ai_suggested_action} readOnly className="readonly" />
            </div>
          )}
          {data.ai_risk_summary && (
            <div className="form-group full-width">
              <label>AI Risk Summary</label>
              <textarea rows={2} value={data.ai_risk_summary} readOnly className="readonly" />
            </div>
          )}
          {data.ai_confidence_score !== null && (
            <div className="form-group">
              <label>AI Confidence Score</label>
              <input
                type="text"
                value={`${(data.ai_confidence_score * 100).toFixed(1)}%`}
                readOnly
                className="readonly"
              />
            </div>
          )}
        </section>
      )}
      
      {/* FOOTER ACTIONS */}
      <div className="form-footer">
        <button
          type="button"
          className="btn-secondary"
          onClick={() => dispatch(resetForm())}
        >
          ↺ Reset Form
        </button>
        <button
          type="button"
          className="btn-primary"
          onClick={() => dispatch(saveComplaint())}
          disabled={saving}
        >
          {saving ? 'Saving...' : '💾 Save Complaint'}
        </button>
      </div>
    </div>
  );
}