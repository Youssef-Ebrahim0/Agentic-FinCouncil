"""Single entrypoint for running FinCouncil locally or inside Docker."""

import argparse
import json

from agents.supervisor import run_council
from core.models import ProposalInput
from infra.config import get_settings


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run FinCouncil demo on a sample proposal.")
    parser.add_argument(
        "--case",
        type=int,
        default=0,
        help="Sample case index from data/sample_cases.json (default: 0)",
    )
    args = parser.parse_args()

    settings = get_settings()
    with settings.sample_cases_path.open("r", encoding="utf-8") as f:
        cases = json.load(f)

    if not 0 <= args.case < len(cases):
        raise SystemExit(f"--case must be between 0 and {len(cases) - 1}")

    proposal = ProposalInput(**cases[args.case])
    print(
        f"Running FinCouncil on: {proposal.title} (${proposal.amount:,.2f})\n")

    result = run_council(proposal)

    print("=== AGENT TRACE ===")
    for idx, step in enumerate(result.trace, 1):
        print(f"{idx}. [{step.speaker}] ({step.step_type}): {step.content}\n")

    print("=== DECISION MEMO ===")
    print(result.memo.model_dump_json(indent=2))
    print(
        f"\nLangSmith Project: {settings.langsmith_project} | Run ID: {result.run_id}"
    )


if __name__ == "__main__":
    main()
