import argparse
import json
from pathlib import Path
from src.evaluator import evaluate_sop
from src.report_generator import generate_markdown_report


def main():
    parser = argparse.ArgumentParser(description="Audit SOP documents against a JSON rubric using Azure AI.")
    parser.add_argument("--doc", required=True, help="Path to the SOP .md or .txt file")
    parser.add_argument("--rubric", default="rubrics/sop_compliance_rubric.json", help="Path to JSON rubric")
    parser.add_argument("--out", default="outputs", help="Output directory for JSON and Markdown reports")
    args = parser.parse_args()

    doc_path = Path(args.doc)
    rubric_path = Path(args.rubric)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    sop_text = doc_path.read_text(encoding="utf-8")
    rubric = json.loads(rubric_path.read_text(encoding="utf-8"))

    print(f"Auditing {doc_path.name} against {rubric['rubric_name']}...")
    result = evaluate_sop(doc_path.name, sop_text, rubric)

    json_out = out_dir / f"{doc_path.stem}_audit.json"
    md_out = out_dir / f"{doc_path.stem}_audit.md"

    json_out.write_text(result.model_dump_json(indent=2), encoding="utf-8")
    md_out.write_text(generate_markdown_report(result), encoding="utf-8")

    print(f"Done! Score: {result.weighted_total_score}/100 ({result.overall_status})")
    print(f"Saved JSON -> {json_out}")
    print(f"Saved Report -> {md_out}")


if __name__ == "__main__":
    main()