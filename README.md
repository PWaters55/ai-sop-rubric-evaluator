# AI SOP & Vendor Rubric Evaluator

An automated Python compliance pipeline that audits **Standard Operating Procedures (SOPs)** and vendor quotes against a weighted JSON rubric using structured LLM outputs (`Pydantic`) and deterministic **human-in-the-loop (HITL)** governance gates.

Built as a practical **Microsoft AI-901** capstone bridging **Supply Chain Quality Assurance**, **Lean Six Sigma** controls, and **Responsible AI** evaluation workflows.

---

## Why This Architecture?

Most basic LLM wrappers return unstructured paragraphs and let the model handle final scoring math. This evaluator enforces three production-minded guardrails:

1. **Strict Structured Outputs (`Pydantic`):** Forces the model to return validated JSON containing an exact `score` (0–100), `status` (`PASS`, `NEEDS_REVIEW`, `FAIL`), verbatim `evidence_quote`, actionable `recommended_fix`, and evaluator `confidence`.
2. **Deterministic Python Scoring:** The LLM extracts evidence and scores individual criteria, while Python independently calculates the weighted total score and applies the final approval gate—never trusting LLM arithmetic.
3. **Human-in-the-Loop Escalation:** Runs at `temperature=0.0` for repeatable audits and automatically forces `requires_human_signoff = True` whenever a score misses the threshold or any criterion's confidence drops below `0.80`.

---

## Project Structure

```text
ai-sop-rubric-evaluator/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── rubrics/
│   └── sop_compliance_rubric.json   # Weighted compliance criteria
├── sample_docs/
│   ├── sop_receiving_good.md        # Clean, compliant sample SOP
│   └── sop_receiving_flawed.md      # Flawed sample SOP (missing safety/escalation steps)
├── src/
│   ├── schemas.py                   # Pydantic output models
│   ├── evaluator.py                 # OpenAI-compatible LLM client + deterministic scorer
│   └── report_generator.py          # Converts JSON scorecard -> Markdown HITL audit report
└── main.py                          # CLI entry point
```

---

## Quick Start

### 1. Clone the Repo & Install Dependencies
```bash
git clone https://github.com/PWaters55/ai-sop-rubric-evaluator.git
cd ai-sop-rubric-evaluator
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and add your API key from any **OpenAI-compatible provider** (such as Google AI Studio / Gemini API, Groq, Azure OpenAI / Microsoft Foundry, or a local Ollama instance). `.env` is listed in `.gitignore` and is never committed.

```bash
cp .env.example .env
```

Example `.env`:
```env
OPENAI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
OPENAI_API_KEY=your_free_api_key_here
OPENAI_MODEL=gemini-2.5-flash
```

### 3. Run an Audit
```bash
python main.py --doc sample_docs/sop_receiving_flawed.md
```

Outputs are saved automatically to `outputs/`:
* **`<doc_name>_audit.json`** — Machine-readable scorecard for downstream dashboards or ERP/QA logs.
* **`<doc_name>_audit.md`** — Human-readable Markdown audit report with remediation steps and a reviewer sign-off checklist.

---

## Sample Rubric Criteria (`sop_compliance_rubric.json`)

| ID | Criterion | Weight | Requirement |
| :--- | :--- | :---: | :--- |
| `REV-01` | Document Control & Versioning | 20% | Document ID, effective date, revision number, and approving owner |
| `SAF-02` | Safety & PPE Requirements | 25% | Explicit PPE, lockout/tagout, or ergonomic handling precautions |
| `PRC-03` | Unambiguous Step-by-Step Procedure | 25% | Numbered active-voice instructions with clear system/ERP steps |
| `EXC-04` | Exception Handling & Escalation | 30% | Clear actions for damaged freight, short ships, RMA, or QA hold |

---

## Tech Stack
* **Language:** Python 3.10+
* **Validation:** Pydantic v2
* **AI Client:** `openai` SDK (configured for free-tier OpenAI-compatible APIs or Azure OpenAI / Microsoft Foundry)
* **Config:** `python-dotenv`

---

## Author
**Paul Waters III**  
* Portfolio: [aguadome.us](https://aguadome.us)  
* GitHub: [@PWaters55](https://github.com/PWaters55)