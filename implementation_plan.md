AI Project Risk Assessment Agent - Implementation Plan
1. Project Definition and Goals
Goal: Develop an intelligent Agentic AI application that autonomously analyzes project artifacts to produce a structured, evidence-based Risk Register. The system uses a "Chain of Thought" and iterative retrieval approach to identify, classify, and substantiate risks.

Core Value Proposition:

Automated risk discovery from unstructured data (docs, logs, plans).
Evidence-based analysis (every risk is backed by citations).
Agentic reasoning (not just keyword search; the agent understands context/gaps).
2. Functional Requirements
Document Ingestion: Load project artifacts (PDF, DOCX, TXT, MD, CSV) from a local data/ directory.
Risk Identification: Automatically detect risks related to Timeline, Scope, and Technical aspects.
Risk Assessment: Classify risk type and assess severity (Low/Medium/High) based on context.
Evidence Linking: Cite specific documents and summaries as proof for each identified risk.
Agentic RAG:
Initial scan of Project Plan.
Iterative retrieval for missing info (e.g., "Schedule mentions X, check Backlog for X").
User Interface:
Streamlit-based web UI.
Dashboard for Agent status/progress.
Interactive Risk Register table.
Evidence inspection panel.
Output: Exportable Risk Register.
3. Non-Functional Requirements
Performance: Responses within reasonable timeframes (Agent iterations visible to user).
UI/UX: "Black and Red" professional theme (Dark Mode aesthetic). High-polish visual design.
Reliability: Robust error handling for API failures or malformed documents.
Security: Local file processing; API keys managed via environment variables.
Scalability (Future): Modular design to swap LLMs or Vector Stores.
4. End-to-End System Architecture
⚠️ Failed to render Mermaid diagram: Parse error on line 16
graph TD
    User[User] -->|Interacts| UI[Streamlit Frontend]
    UI -->|Triggers Analysis| AgentOrchestrator[Agent Orchestrator]
    
    subgraph "Backend (Python)"
        AgentOrchestrator -->|Controls| RiskAgent[Risk Analysis Agent]
        RiskAgent -->|Uses| RAGEngine[RAG Engine]
        
        RAGEngine -->|Embeds/Queries| VectorDB[ChromaDB]
        RAGEngine -->|Reads| DocLoader[Document Loader]
        
        DocLoader -->|Reads| DataFolder[./data/ Directory]
    end
    
    subgraph "External Services"
        RiskAgent -->|Inference| GeminiAPI[Google AI Studio (Gemini)]
        RAGEngine -->|Embeddings| GeminiEmbeddings[Google GenAI Embeddings]
    end
    
    RiskAgent -->|Returns specific structured data| UI
5. Detailed Data Flow
Initialization:
System starts, indexes data/ folder into ChromaDB (if not present).
User clicks "Start Analysis" on Streamlit UI.
Agent Loop (Iterative):
Step 1: Agent queries for "Project Plan" or "Overview".
Step 2: LLM analyzes retrieved context.
Step 3: LLM identifies Potential Risks and "Knowledge Gaps".
Step 4: Agent formulates new queries to fill gaps (e.g., "timeline delays", "bug reports").
Step 5: RAG Engine retrieves supporting docs.
Step 6: Agent refines Risk Register entries with new evidence.
Repeat untill saturation or max iterations.
Finalization:
Agent compiles final structured JSON: [{Risk, Type, Severity, Evidence/Citations}].
Presentation:
Streamlit renders JSON into a styled Table/Cards.
User can click a risk to see the underlying text snippet (Evidence).
6. Component Responsibilities
Component	Responsibility
Streamlit UI	Presentation layer. Handles user input, displays progress logs, renders the Risk Register with custom CSS styling.
Agent Orchestrator	Manages the lifecycle of the analysis. Maintains state (current thoughts, findings, history).
Risk Analysis Agent	The "Brain". Prompts Gemini to analyze text, decide what to look for next, and classify risks.
RAG Engine	Handles embedding generation (Gemini), vector storage (ChromaDB), and semantic search.
Document Loader	Utilities to parse text from files in data/.
7. Streamlit UI Structure & Theme
Theme Configuration (.streamlit/config.toml):

Base: Dark
Primary Color: Red (#FF4B4B or custom deep red)
Background: Black (#0E1117)
Secondary Background: Dark Grey (#262730)
Text: White
Layout:

Sidebar:
Title: "AI Risk Assessment"
Status Indicators: "System Ready", "LLM Connected".
"Start Analysis" Button.
Debug/Logs Expander.
Main Area:
Hero Section: "Project Risk Agent" header with brief animation/logo.
Live Agent Feed: A chat-like or log view showing what the agent is doing (e.g., "Retrieving Project Plan...", "Analyzing Scope...").
Results Section:
Summary Metrics (High/Med/Low counts).
Risk Register: A styled DataFrame or Card layout.
Evidence Viewer: When a risk is selected, show the source document excerpt on the side or in a modal.
8. Agent Workflows & Role Definitions
Role: Senior Project Risk Manager Persona: Analytical, detail-oriented, skeptical. Looks for inconsistencies between plans and reality (logs).

Workflow (The "Loop"):

Goal: Build Risk Register.
Observation: Current retrieved context.
Thought: "I have the plan, but no timeline. I need to search for 'schedule' or 'gantt'."
Action: search_documents(query="project schedule constraints")
Observation: "Found document 'timeline_v2.txt' mentioning a delay in Q3."
Thought: "This is a meaningful risk. I will add it to the register and check for mitigation strategies."
Action: add_risk(...) OR search_documents("mitigation Q3 delay")
9. RAG Retrieval Logic
Embedding Model: models/embedding-001 (Google).
Chunking: RecursiveCharacterTextSplitter (chunk_size=1000, overlap=200).
Vector Store: ChromaDB (Persistent).
Search Strategy: MMR (Maximal Marginal Relevance) to ensure diversity of evidence, not just repetitive matches.
10. Google AI Studio API Integration
Library: google-generativeai.
Model: gemini-1.5-pro (preferred for large context window) or gemini-1.5-flash (for speed/iterations).
Configuration:
Temperature: 0.2 (Low for factual consistency).
System Instruction: "You are an AI Risk Auditor..."
API Key: Stored in .env as GOOGLE_API_KEY.
11. Folder Structure
/
├── .streamlit/
│   └── config.toml      # Theme settings
├── data/                # [MANDATORY] Project artifacts (PDF, TXT, etc.)
├── src/
│   ├── app.py           # Streamlit Entry point
│   ├── agent.py         # Agent Logic
│   ├── rag_engine.py    # ChromaDB & Embedding logic
│   ├── loader.py        # File processors
│   ├── utils.py         # Helpers
│   └── ui_components.py # Custom visual elements
├── .env                 # API Keys
├── requirements.txt     # Python dependencies
└── README.md
12. Dependencies & Environment
requirements.txt:

streamlit
google-generativeai
chromadb
langchain
langchain-google-genai
langchain-community
pypdf
python-dotenv
pandas
plotly
13. Implementation Roadmap
Phase 1: Foundation (Day 1)
 Set up Python environment.
 Implement loader.py to read files from data/.
 Set up ChromaDB and Google Embeddings in rag_engine.py.
 Verify simple retrieval ("Find the project plan").
Phase 2: The Agent (Day 1-2)
 Create agent.py using google-generativeai or LangChain.
 Implement the "Analysis Loop" (Thought -> Search -> Update).
 define Structured Output (JSON) for the Risk Register.
Phase 3: Frontend & Visualization (Day 2)
 Build app.py with Streamlit.
 Apply Black/Red CSS styling.
 Connect "Start" button to Agent function.
 Display streaming "Thoughts" to the user.
Phase 4: Refinement (Day 3)
 Tune prompts for better Risk categorization.
 Test with various document types.
 Implement "Evidence Link" click-throughs.
14. Milestones & Deliverables
M1: Data Pipeline: Can ingest docs and answer questions.
M2: Agent Prototype: Can identify 1 risk from 1 doc autonomously.
M3: Full Loop: Agent iterates through multiple docs to build a list.
M4: Beta UI: Full dark-themed UI connected to backend.
15. Testing & Evaluation
Unit Tests: Test document parsers.
Evaluation: Create a "Golden Dataset" of known risks in a sample project and measure Agent recall.
16. Future Scalability
Multi-Agent: Separate agents for "Technical Review", "Financial Review", and "Managerial Review".
Cloud database: Move ChromaDB to Pinecone or scalar cloud solution for larger datasets.