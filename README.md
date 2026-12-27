# ContraDuo ⚖️
### AI-Powered Contract Intelligence & Review Platform

ContraDuo is an AI-powered platform for analysing contracts, identifying risky clauses, generating negotiation suggestions, and screening contractual provisions for potential compliance issues.

Built with **Streamlit, LangGraph, RAG, Gemini and Groq**, it combines specialised AI agents with human-in-the-loop review.

## Features

- **Contract Analysis:** Upload PDF and image-based contracts with text extraction and OCR.
- **Hybrid RAG:** Combines semantic search and SQLite FTS5 keyword retrieval.
- **Negotiation Agent:** Generates alternative clause wording based on contractual roles and negotiation stance.
- **Independent Critic:** Evaluates proposed clauses and provides feedback for revisions.
- **Legal Compliance Agent:** Screens clauses against configured requirements and identifies potential concerns and missing provisions.
- **Human Review:** Approve, reject or edit AI-generated recommendations.
- **Contract Q&A:** Ask questions about uploaded contracts using retrieved document context.
- **Analysis Tools:** Money Map, Clause Constellation, compliance checklist and personal-data masking.
- **Reports:** Generate PDF review reports and JSON audit records.

## Architecture

```text
Contract Upload
      |
Text Extraction & OCR
      |
Clause Extraction
      |
Hybrid RAG Retrieval
      |
Negotiation Agent
      |
Independent Critic
      |
Human Review
      |
PDF + JSON Export

Legal Compliance Agent
      |
Configured Rules + Evidence
      |
Compliance Findings
```

The compliance workflow operates separately from the main negotiation pipeline.

## Tech Stack

| Component | Technology |
|---|---|
| Interface | Streamlit |
| Agent orchestration | LangGraph |
| LLMs | Google Gemini, Groq |
| Embeddings | Sentence Transformers |
| Retrieval | SQLite FTS5 + Semantic Search |
| Database | SQLite |
| PDF processing | pypdf, fpdf2 |
| Validation | Pydantic |

## Project Structure

```text
ContraDuo/
├── agents/          # AI agents and LangGraph workflow
├── rag/             # Retrieval and contract Q&A
├── analysis/        # Compliance and analysis tools
├── views/           # Application pages
├── ui/              # Shared UI components
├── tests/           # Automated tests
├── app.py           # Application entry point
├── retriever.py     # Document ingestion and retrieval
├── llm_config.py    # LLM configuration
├── performance.py   # Performance monitoring
├── playbook_data.json
└── requirements.txt
```

## Getting Started

**1. Clone the repository**

```bash
git clone https://github.com/abhaumik107/ContraDuo.git
cd ContraDuo
```

**2. Create a virtual environment**

```bash
python -m venv .venv
.venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure API keys**

Create a `.env` file:

```env
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
```

**5. Run the application**

```bash
streamlit run app.py
```

## Testing

```bash
python -m unittest discover -s tests
```

## Important Notes

- AI-generated findings and suggested clauses require independent verification.
- Compliance screening does not constitute legal advice or certification.
- API keys must never be committed to GitHub.
- Persistent storage must be configured appropriately for deployment.

---

**ContraDuo — Smarter contract analysis through AI and human review.**
