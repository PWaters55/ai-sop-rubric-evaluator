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