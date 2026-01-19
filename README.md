# AI Project Risk Assessment Agent

An intelligent Agentic AI application that autonomously analyzes project artifacts to produce a structured, evidence-based Risk Register using Agentic RAG.

## 🎯 Overview

This system uses **local embeddings** for RAG and **Gemini** for reasoning to automatically:
- Analyze project documents (plans, backlogs, logs, retrospectives)
- Identify and classify risks (Timeline, Scope, Technical, Resource)
- Assess risk severity (Low, Medium, High)
- Provide evidence-based citations for each risk
- Iteratively retrieve documents until risks are well-supported

## 🏗️ Architecture

- **Frontend**: HTML5 + Bootstrap 5 (Flask served)
- **Backend**: Flask (Python)
- **Reasoning LLM**: OpenRouter (NVIDIA Nemotron-3-12b)
- **Embeddings**: LOCAL (sentence-transformers, all-MiniLM-L6-v2)
- **Vector Store**: ChromaDB (persistent)
- **Agentic RAG**: Iterative retrieval with Agentic reasoning

**Key Point**: Embeddings are 100% local (no Google embedding APIs). Only Gemini is used for reasoning.

## 📋 Prerequisites

- Python 3.8+
- Google AI Studio API key (for Gemini reasoning only)

## 🚀 Installation

### 1. Clone the repository
```bash
cd risk_assesment_projet
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up environment variables
Create a `.env` file in the root directory:
```
GOOGLE_API_KEY=your_google_api_key_here
```

### 4. Add project documents
Place your project artifacts in the `data/` directory:
- Supported formats: PDF, DOCX, TXT, MD, CSV
- Examples: project plans, backlogs, retrospectives, logs, reports

## 🧪 Testing

### Phase 1: Foundation
Test document loader:
```bash
python src/loader.py
```

Test RAG engine (local embeddings):
```bash
python src/rag_engine.py
```

Run full Phase 1 verification:
```bash
python verify_phase1.py
```

### Phase 2: Agent
Test the Risk Analysis Agent:
```bash
python src/agent.py
```

Run full Phase 2 verification:
```bash
python verify_phase2.py
### Phase 3: Web Dashboard
Start the Flask application:
```bash
python app.py
```
Open `http://localhost:5000` in your browser.

**Using the Upload Feature:**
1.  **Select Files**: Click "Choose Files" in the "Upload Documents" section.
    - Supported formats: PDF, DOCX, TXT, MD, CSV
2.  **Upload & Index**: Click "Upload & Re-index".
    - Files are saved to the `data/` directory.
    - The RAG engine automatically clears the old index and re-indexes ALL documents (old + new).
3.  **Analyze**: Click "Re-index & Analyze" to run the agent on the updated knowledge base.

To run automated verification for Phase 3:
```bash
python verify_phase3.py
```

## 📁 Project Structure

```
/
├── .streamlit/
│   └── config.toml      # Theme settings
├── data/                # [MANDATORY] Project artifacts
│   ├── project_plan.txt
│   ├── retrospective_march.md
│   ├── backlog.csv
│   └── technical_log.txt
├── frontend/            # [NEW] HTML/CSS/JS Assets
│   └── index.html       # Dashboard UI
├── src/
│   ├── app.py           # Flask Backend Entry point
│   ├── agent.py         # Agent Logic (OpenRouter/Nemotron)
│   ├── rag_engine.py    # ChromaDB & Local Embedding logic
│   ├── loader.py        # File processors
│   └── utils.py         # Helpers
├── .env                 # API Keys
├── requirements.txt     # Dependencies
├── verify_phase1.py     # Phase 1 tests
├── verify_phase2.py     # Phase 2 tests
└── README.md
```

## 📊 Current Status

✅ **Phase 1: Foundation** (Complete)
- Document loader implemented
- RAG engine with LOCAL embeddings (sentence-transformers)
- ChromaDB configured and tested
- Utility functions ready

✅ **Phase 2: The Agent** (Complete)
- Risk Analysis Agent with Gemini 2.0 Flash
- Iterative agentic RAG workflow
- Structured risk extraction (JSON)
- Evidence-based risk categorization

✅ **Phase 3: Frontend & Visualization** (Complete)
- Flask Web App Dashboard
- Document Upload & Auto-indexing
- Data visualization (Charts/Tables)
⏳ **Phase 4: Refinement** (Pending)

## 🔧 Configuration

### Streamlit Theme
Black and Red professional theme configured in `.streamlit/config.toml`:
- Background: Black (#0E1117)
- Primary: Red (#FF4B4B)
- Dark mode aesthetic

### Architecture Details
- **Embeddings**: Fully local using sentence-transformers (all-MiniLM-L6-v2)
  - No Google embedding API calls
  - No quotas or rate limits for RAG
  - Model downloads automatically on first run
- **Reasoning**: Gemini 2.0 Flash via Google AI Studio
  - Used only for agent decision-making
  - Low temperature (0.2) for consistency
  - System instructions for risk management role

## 📝 License

This project is part of JobInTech Kit.

## 🤝 Support

For issues or questions, refer to the implementation_plan.md for detailed architecture and design decisions.
