# ⚡ TechBrief AI

### Autonomous Live Web Research Agent

An AI-powered research agent that searches the web, extracts relevant information, and generates structured, quality-scored intelligence briefs.

Built using **Python, LangChain, Groq API, Qwen, DuckDuckGo Search, Pydantic, and Streamlit.**

**🚀 [Live Demo](https://techbrief-intelligence.streamlit.app/) | 📂 [GitHub Repository](https://github.com/debrajj-pal/techbrief-ai)**

---

## ✨ Key Features

- **Two-Stage Agentic Pipeline:** Separates live web retrieval from structured AI-powered information extraction.
- **Resilient Web Search:** Multi-backend search with fallback mechanisms and timeout handling.
- **Structured AI Outputs:** Uses Pydantic schemas to validate research findings.
- **Mission Control Dashboard:** Interactive Streamlit interface with real-time progress, activity timeline, quality scores, and verification statuses.
- **Research Modes:** Quick Snapshot, Deep Technical Dive, and Investor / Business Angle.
- **Follow-up Q&A:** Answers questions using the active research brief.
- **Export Options:** Download reports in JSON, CSV, and Markdown formats.

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    U(["👤 User Query"])

    subgraph P["01 · PRESENTATION"]
        direction TB
        UI["Streamlit UI"]
        MODE["Query & Research Mode"]
        UI --> MODE
    end

    subgraph R["02 · STAGE 1: WEB RETRIEVAL"]
        direction TB
        DDG["DuckDuckGo Search"]
        FB["Multi-Backend Fallback"]
        CTX["Retrieved Web Context"]
        DDG --> FB --> CTX
    end

    subgraph A["03 · STAGE 2: AI EXTRACTION"]
        direction TB
        LC["LangChain"]
        GROQ["Groq API · Qwen"]
        EX["Structured Extraction"]
        PY["Pydantic Validation"]
        BR[("ResearchBrief")]
        LC --> GROQ --> EX --> PY --> BR
    end

    subgraph O["04 · OUTPUT"]
        direction TB
        F["Structured Findings"]
        Q["Quality Scores"]
        V["Verification Status"]
        QA["Follow-up Q&A"]
        E["JSON · CSV · Markdown"]
    end

    DASH(["🖥️ Mission Control Dashboard"])

    U --> UI
    MODE --> DDG
    CTX --> LC
    BR --> F & Q & V & QA & E
    F & Q & V & QA & E --> DASH

    style P fill:#0F172A,stroke:#22D3EE,color:#fff
    style R fill:#171747,stroke:#818CF8,color:#fff
    style A fill:#292014,stroke:#FBBF24,color:#fff
    style O fill:#052E26,stroke:#34D399,color:#fff
```

---

## 🛠️ Tech Stack

| Category        | Technologies              |
| --------------- | ------------------------- |
| Language        | Python                    |
| LLM & Inference | Groq API, Qwen            |
| Orchestration   | LangChain                 |
| Web Search      | DuckDuckGo (`ddgs`)       |
| Validation      | Pydantic                  |
| Frontend        | Streamlit, Custom CSS     |
| Deployment      | Streamlit Community Cloud |

---

## 📁 Project Structure

```text
techbrief-ai/
├── app.py
├── agent.py
├── schemas.py
├── tools.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 Installation & Setup

**1. Clone the repository**

```bash
git clone https://github.com/debrajj-pal/techbrief-ai.git
cd techbrief-ai
```

**2. Create and activate virtual environment**

```bash
python -m venv venv
```

Windows:

```powershell
venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure API key**

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

**5. Run the application**

```bash
streamlit run app.py
```

---

## 👨‍💻 Author

**Debraj Pal**

B.Tech, Computer Science & Engineering
KIIT University

[LinkedIn](https://www.linkedin.com/in/debrajpal05) • [GitHub](https://github.com/debrajj-pal)

---
<img width="950" height="472" alt="Screenshot 2026-12-23 214926" src="https://github.com/user-attachments/assets/2b196c84-86e7-42fd-b363-bd2eabca55b4" />
<img width="959" height="534" alt="Screenshot 2026-12-23 214908" src="https://github.com/user-attachments/assets/7a3c6dcd-5eb8-4359-8497-ff1c55490920" />
<img width="953" height="501" alt="Screenshot 2026-12-23 214807" src="https://github.com/user-attachments/assets/81967457-2023-4c56-88e0-3129ce58ad3b" />

