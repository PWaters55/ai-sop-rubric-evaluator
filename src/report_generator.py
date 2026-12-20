from datetime import datetime
from src.schemas import SOPAuditResult


def generate_markdown_report(result: SOPAuditResult) -> str:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        f"# SOP Compliance Audit Report: `{result.document_name}`",
        "",
        f"**Audit Date:** {timestamp}  ",
        f"**Weighted Score:** **{result.weighted_total_score} / 100**  ",
        f"**Overall Status:** **`{result.overall_status}`**  ",
        f"**Human Sign-Off Required:** `{'YES' if result.requires_human_signoff else 'NO'}`  ",
        "",
        "## Executive Summary",
        result.executive_summary,
        "",
        "## Criterion-by-Criterion Scorecard",
        "| ID | Criterion | Score | Status | Confidence | Evidence Quote |",
        "| :--- | :--- | :---: | :---: | :---: | :--- |",
    ]

    for ev in result.evaluations:
        quote = ev.evidence_quote.replace("|", "\\|").replace("\n", " ")
        lines.append(
            f"| `{ev.criterion_id}` | {ev.criterion_name} | {ev.score} | **{ev.status}** | {ev.confidence:.2f} | \"{quote}\" |"
        )

    lines.extend(["", "## Remediation & Reviewer Sign-Off"])
    for ev in result.evaluations:
        if ev.status != "PASS" or ev.score < 100:
            lines.append(f"- **`{ev.criterion_id}` ({ev.criterion_name}):** {ev.recommended_fix}")

    if result.requires_human_signoff:
        lines.extend([
            "",
            "---",
            "### Reviewer Action Required",
            "- [ ] Verified cited evidence against live plant/ERP SOP",
            "- [ ] Approved remediation action items",
            "- **Reviewer Name / Date:** ___________________________",
        ])

    return "\n".join(lines)