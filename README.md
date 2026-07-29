# 🏥 Pharma Complaint AI — Intelligent Quality Assurance Intake System

<p align="center">
  <img src="https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=white" />
  <img src="https://img.shields.io/badge/Redux_Toolkit-764ABC?logo=redux&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/LangGraph-1C3C3C?logo=langchain&logoColor=white" />
  <img src="https://img.shields.io/badge/Groq_LLM-F55036?logo=openai&logoColor=white" />
  <img src="https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white" />
  <img src="https://img.shields.io/badge/SQLAlchemy_2.0-D71F00?logo=python&logoColor=white" />
</p>

<p align="center">
  <b>AI-powered pharmaceutical complaint intake with natural language processing, document extraction, and automated risk assessment.</b>
</p>

<p align="center">
  <a href="#-demo">🎬 Demo</a> •
  <a href="#-architecture">🏗️ Architecture</a> •
  <a href="#-features">✨ Features</a> •
  <a href="#-quick-start">🚀 Quick Start</a> •
  <a href="#-api-docs">📡 API</a>
</p>

---

## 🎯 What It Does

A Quality Assurance officer receives a customer complaint — maybe a phone call about discolored capsules, or an email about foreign particles in an API batch. Instead of manually filling out a 15-field form, they simply **describe the issue in plain English** or **drag-and-drop a PDF/email**. 

The AI Co-Pilot:
1. **Understands** the natural language input
2. **Extracts** structured data (product name, batch number, quantity, dates)
3. **Classifies** pharmaceutical risk severity (Minor / Major / Critical)
4. **Suggests** next actions (QA investigation, batch hold, replacement)
5. **Auto-populates** the complaint form — no manual data entry
6. **Persists** everything to a PostgreSQL database with full audit trails

> *"Apollo Pharmacy reported discolored capsules in Amoxicillin 500mg, batch AMX240501, 48 capsules affected."*  
> → Form filled automatically. Severity: **Major**. Action: *Route to QA investigation.*

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              FRONTEND (React + Redux)                       | 
│  ┌─────────────────────────┐    ┌─────────────────────────────────────────┐ │
│  │   Log Complaint Form    │◄───│         AI Co-Pilot Assistant           | |
│  │  (Left Panel — Redux)   │    │   (Right Panel — Chat & File Upload)    | |
│  │                         │    │                                         | |
│  │  • Product Details      │    │  • Natural Language Input               | |
│  │  • Batch Information    │    │  • Drag & Drop PDF/DOCX/TXT             | |
│  │  • Complaint Details    │    │  • Real-time Extraction Progress        | |
│  │  • AI Risk Assessment   │    │  • Chat History                         | |
│  └─────────────────────────┘    └─────────────────────────────────────────┘ │
│                              │                                              │
│                              ▼                                              │
│                    Axios HTTP + Redux Async Thunks                          │
└─────────────────────────────────────────────────────────────────────────────┘
                                         │
                                         ▼ HTTP/JSON
┌─────────────────────────────────────────────────────────────────────────────┐
│                           BACKEND (FastAPI + Async)                         │
│                                                                             │
│   ┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────┐  │
│   │  /complaints │    │    /chat     │    │   /upload    │    │ /health  │  │
│   │   (CRUD)     │    │  (AI Agent)  │    │ (Documents)  │    │ (Status) │  │
│   └──────┬───────┘    └──────┬───────┘    └──────┬───────┘    └──────────┘  │
│          │                   │                    │                         │
│          └───────────────────┬┴────────────────────┘                        │
│                              ▼                                              │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │              SERVICE LAYER (Business Logic & Validation)            |   |
│   │   • Complaint CRUD Operations    • Pydantic Schema Validation       │   │
│   │   • Partial Update Merging       • Defensive Date/Number Parsing    │   │
│   └─────────────────────────────────────────────────────────────────────┘   │
│                              │                                              │
│                              ▼                                              │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │              LANGGRAPH AI AGENT (Stateful Workflow Graph)           |   |
│   │                                                                     |   |
│   │   ┌─────────────┐     ┌─────────────┐     ┌─────────────────────┐   |   |
│   │   │   START     │────►│   EXTRACT   │────►│       REPLY         │   |   |
│   │   │             │     │   NODE      │     │       NODE          │   |   |
│   │   └─────────────┘     │  (Groq LLM) │     │  (Groq LLM)         │   |   |
│   │                       │             │     │                     │   |   |
│   │                       │ • Intent    │     │ • Friendly Response │   |   |
│   │                       │   Detection │     │ • Confirmation      │   |   |
│   │                       │ • Field     │     │ • Next Steps        │   |   |
│   │                       │   Extraction│     └─────────────────────┘   |   |
│   │                       │ • Risk      │              │                |   |
│   │                       │   Assessment│              ▼                |   |
│   │                       └─────────────┘           END                 │   |
│   └─────────────────────────────────────────────────────────────────────┘   |
│                              │                                              │
│                              ▼                                              │
│   ┌─────────────────────────────────────────────────────────────────────┐   |
│   │              DATA LAYER (SQLAlchemy 2.0 + Async PostgreSQL)         |   |
│   │   • Asyncpg Driver    • Connection Pooling    • Enum Constraints    |   |
│   │   • Indexed Columns   • Audit Trail (source_text)                   |   |
│   └─────────────────────────────────────────────────────────────────────┘   |
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## ✨ Features

### 🤖 AI-Powered Intake Tools

| Tool | Description | Trigger |
|------|-------------|---------|
| **📝 Log Complaint** | Natural language → structured form data | Type complaint in chat |
| **✏️ Edit Complaint** | Update specific fields via conversation | "Sorry, the batch number is..." |
| **📄 Document Extraction** | PDF/DOCX/TXT → auto-populated form | Drag & drop file upload |
| **🧠 Risk Assessment** | AI classifies severity & suggests actions | Runs automatically with every intake |

### 🎨 Frontend
- **Two-panel layout**: Form (left) + AI Assistant (right)
- **Drag & drop file upload** with extraction progress bar
- **Real-time form population** via Redux state management
- **Google Inter font** for clean, professional typography
- **Responsive design** — works on tablets and desktops

### ⚙️ Backend
- **Async FastAPI** — non-blocking I/O for high throughput
- **Pydantic v2** — automatic request validation & OpenAPI docs
- **SQLAlchemy 2.0** — type-safe ORM with async PostgreSQL support
- **LangGraph** — production-grade stateful AI agent workflows
- **Groq LLM** — fast inference with `gemma2-9b-it`
- **Defensive programming** — graceful fallbacks for AI failures, invalid dates, malformed input

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+ (or use SQLite for quick testing)
- [Groq API Key](https://console.groq.com/keys) (free tier available)

### 1. Clone & Setup Backend

```bash
git clone https://github.com/yourusername/pharma-complaint-ai.git
cd pharma-complaint-ai/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your Groq API key
```

### 2. Configure Database

```bash
# Create PostgreSQL database
createdb pharma_complaints

# Or use SQLite for quick testing (edit .env):
# DATABASE_URL=sqlite+aiosqlite:///./pharma.db
```

### 3. Start Backend

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API docs will be available at: **`http://localhost:8000/docs`**

### 4. Setup Frontend

```bash
cd ../frontend
npm install
npm run dev
```

Open **`http://localhost:5173`** in your browser.

---

## 📡 API Endpoints

### Complaints
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/complaints/` | Create new complaint |
| `GET` | `/complaints/` | List complaints (paginated) |
| `GET` | `/complaints/{id}` | Get single complaint |
| `PATCH` | `/complaints/{id}` | Partial update (AI Edit Tool) |
| `DELETE` | `/complaints/{id}` | Delete complaint |

### AI Co-Pilot
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/chat/` | Process natural language input |
| `POST` | `/upload/` | Extract from PDF/DOCX/TXT |

### Health
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Service health check |

---

## 🧠 How the AI Agent Works

The LangGraph agent is a **state machine** with two nodes:

```
┌─────────┐    ┌──────────────┐    ┌─────────────┐    ┌───────┐
│  START  │───►│ EXTRACT NODE │───►│ REPLY NODE  │───►│  END  │
└─────────┘    └──────────────┘    └─────────────┘    └───────┘
```

### Extract Node
1. Receives user input + current form state
2. Sends structured prompt to Groq LLM with:
   - Intent detection rules (create/update/extract/chat)
   - Field extraction schema (all 15 form fields)
   - Pharmaceutical risk assessment guidelines
   - Current form context (for merge logic)
3. Parses JSON response with regex fallback
4. Returns structured data + risk assessment

### Reply Node
1. Receives extraction results
2. Generates human-friendly confirmation message
3. Includes severity classification and suggested actions

### Why LangGraph?
- **Observable**: Every step is logged and debuggable
- **Extensible**: Easy to add retry loops, human approval gates, or multi-step reasoning
- **Stateful**: Can persist long-running workflows across requests

---

## 📁 Project Structure

```
pharma-complaint-ai/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── endpoints/
│   │   │       ├── complaints.py      # REST CRUD endpoints
│   │   │       ├── chat.py            # AI chat endpoint
│   │   │       └── upload.py          # Document upload endpoint
│   │   ├── core/
│   │   │   ├── config.py              # Pydantic settings (.env loader)
│   │   │   └── llm.py                 # Groq LLM initialization
│   │   ├── db/
│   │   │   ├── base.py                # Async engine & session factory
│   │   │   └── init_db.py             # Table creation script
│   │   ├── models/
│   │   │   └── complaint.py           # SQLAlchemy ORM models
│   │   ├── schemas/
│   │   │   └── complaint.py           # Pydantic request/response schemas
│   │   ├── services/
│   │   │   └── complaint_service.py  # Business logic layer
│   │   ├── agents/
│   │   │   ├── schemas.py             # LLM structured output schemas
│   │   │   └── complaint_agent.py     # LangGraph state machine
│   │   └── utils/
│   │       ├── date_parser.py         # Defensive date parsing
│   │       └── document_parser.py     # PDF/DOCX/TXT extraction
│   ├── main.py                        # FastAPI app entry point
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ComplaintForm.jsx      # Left panel form
│   │   │   └── AIAssistant.jsx        # Right panel chat & upload
│   │   ├── services/
│   │   │   └── api.js                 # Axios HTTP client
│   │   ├── store/
│   │   │   ├── store.js               # Redux store configuration
│   │   │   ├── complaintSlice.js      # Form state management
│   │   │   └── chatSlice.js           # Chat state management
│   │   ├── App.jsx                    # Root layout
│   │   ├── App.css                    # Complete stylesheet
│   │   └── main.jsx                   # Entry point with Redux Provider
│   ├── index.html
│   └── package.json
│
└── README.md
```

---

## 🧪 Example Usage

### Create a Complaint via Chat
```bash
curl -X POST http://localhost:8000/chat/ \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Apollo Pharmacy reported discolored capsules in Amoxicillin capsules 500 mg. Batch AMX240501. 48 capsules affected."
  }'
```

**Response:**
```json
{
  "reply": "I've logged this complaint. Severity: Major. Suggested action: Route to QA investigation and issue replacement.",
  "extracted_complaint": {
    "product_name": "Amoxicillin Capsules",
    "product_strength": "500 mg",
    "batch_lot_number": "AMX240501",
    "quantity_affected": 48,
    "quantity_unit": "capsules",
    "complaint_source": "Apollo Pharmacy",
    "complaint_type": "Discolored capsules",
    "ai_severity_classification": "Major",
    "ai_suggested_action": "Route to QA investigation and issue replacement"
  },
  "action": "create",
  "complaint_id": 1
}
```

### Update via Chat
```bash
curl -X POST http://localhost:8000/chat/ \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Sorry, the batch number is BMX24602",
    "complaint_id": 1,
    "current_complaint": { "product_name": "Amoxicillin Capsules", "batch_lot_number": "AMX240501" }
  }'
```

### Upload Document
```bash
curl -X POST http://localhost:8000/upload/ \
  -F "file=@complaint.pdf"
```

---

## 💡 Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| **Async SQLAlchemy + asyncpg** | FastAPI is async-native. Sync DB calls would block the event loop and kill concurrency. |
| **Redux Toolkit over useState** | Form and chat are sibling components. Redux provides a single source of truth without prop drilling. |
| **PATCH for updates** | The AI only knows what changed. PATCH allows partial updates without overwriting untouched fields. |
| **Structured LLM output** | Free-form LLM text is unreliable in production. Pydantic schemas enforce a contract between model and app. |
| **source_text audit field** | In regulated industries, every AI decision must be traceable to its source input. |
| **Defensive date/number parsing** | The LLM might return "next Tuesday." We parse safely and fall back to `None` rather than crash. |
| **Service layer separation** | Business logic is centralized, testable, and reusable — not scattered across route handlers. |

---

## 🔮 Future Enhancements

- [ ] **Human-in-the-loop approval** — QA manager approves AI risk classifications before DB commit
- [ ] **Multi-turn conversation memory** — Persist chat history in Redis for context-aware follow-ups
- [ ] **Email (.eml) parsing** — Extract complaint details directly from forwarded customer emails
- [ ] **Batch processing** — Upload a ZIP of complaint PDFs and process them asynchronously with Celery
- [ ] **Analytics dashboard** — Complaint trends, severity distribution, resolution time metrics
- [ ] **Role-based access** — Different permissions for QA officers, managers, and auditors

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<p align="center">
  Built with ❤️ for pharmaceutical quality assurance teams.
  <br/>
  <sub>AI should handle the paperwork. Humans should handle the science.</sub>
</p>
