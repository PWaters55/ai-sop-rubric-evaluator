import json
import os
from dotenv import load_dotenv
from openai import AzureOpenAI
from src.schemas import SOPAuditResult

load_dotenv()


def get_client() -> AzureOpenAI:
    return AzureOpenAI(
        azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
        api_key=os.environ["AZURE_OPENAI_API_KEY"],
        api_version=os.environ.get("AZURE_OPENAI_API_VERSION", "2024-08-01-preview"),
    )


def evaluate_sop(doc_name: str, sop_text: str, rubric: dict) -> SOPAuditResult:
    client = get_client()
    deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-mini")

    system_prompt = (
        "You are a senior Supply Chain Quality Assurance Auditor. "
        "Evaluate the provided Standard Operating Procedure (SOP) strictly against the JSON rubric. "
        "Cite exact quotes as evidence. Never invent steps that are not written in the document. "
        "Flag requires_human_signoff=True whenever any criterion scores below 75 or confidence is below 0.80."
    )

    user_prompt = f"""
Document Name: {doc_name}

Rubric:
{json.dumps(rubric, indent=2)}

SOP Content:
\"\"\"
{sop_text}
\"\"\"
"""

    response = client.beta.chat.completions.parse(
        model=deployment,
        temperature=0.0,  # Deterministic scoring for repeatable QA audits
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format=SOPAuditResult,
    )

    result: SOPAuditResult = response.choices[0].message.parsed

    # Recalculate weighted score deterministically in Python (never trust LLM math)
    weights = {c["id"]: c["weight"] for c in rubric["criteria"]}
    total_weight = sum(weights.values()) or 100
    weighted_sum = sum(
        ev.score * weights.get(ev.criterion_id, 0) for ev in result.evaluations
    )
    result.weighted_total_score = round(weighted_sum / total_weight, 2)

    # Enforce deterministic governance threshold
    threshold = rubric.get("passing_threshold", 80)
    low_conf = any(ev.confidence < 0.80 for ev in result.evaluations)
    if result.weighted_total_score >= threshold and not low_conf:
        result.overall_status = "APPROVED"
        result.requires_human_signoff = False
    elif result.weighted_total_score >= 60 or low_conf:
        result.overall_status = "HUMAN_REVIEW_REQUIRED"
        result.requires_human_signoff = True
    else:
        result.overall_status = "REJECTED"
        result.requires_human_signoff = True

    return result