/**
 * App Component — Root layout.
 * Two-panel design: Complaint Form (left) | AI Assistant (right).
 */

import ComplaintForm from './components/ComplaintFrom';
import AIAssistant from './components/AIAssistant';
import './App.css';

function App() {
  return (
    <div className="app-container">
      <div className="panel left">
        <ComplaintForm />
      </div>
      <div className="panel right">
        <AIAssistant />
      </div>
    </div>
  );
}

export default App;
