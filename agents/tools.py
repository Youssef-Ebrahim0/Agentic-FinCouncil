""" Deterministic and external @tool functions used by the worker agent"""

import json
from pathlib import Path
from langchain_core.tools import tool
from core.rules import compute_financial_metrics, get_doa_tier, evaluate_signoff_requirement
from infra.config import get_settings

MAX_WEB_SEARCH_CHARS = 1000


def load_policies(policies_path: Path | None = None) -> list[dict]:
    """load corporate policies from json"""
    path = policies_path or get_settings().policies_path
    with open(path, "r") as f:
        return json.load(f)


def search_policies_text(topic: str, policies_path: Path | None = None) -> str:
    """ Match a topic query against policies.json and return readable clauses."""

    policies = load_policies(policies_path)
    tokens = {word.strip(".,?!").lower()
              for word in topic.split() if len(word) > 2}

    scored: list[tuple[int, dict]] = []
    for policy in policies:
        haystack = " ".join(
            [policy.get("topic", ""), policy.get("rule", ""),
             " ".join(policy.get("clauses", []))]
        ).lower()
        hits = sum(1 for tok in tokens if tok in haystack)
        if hits > 0:
            scored.append((hits, policy))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    top_items = [item for _, item in scored[:3]] or policies[:3]

    lines = [
        f"[{policy['id']}] {policy['topic']} - {policy['rule']}\n" +
        "\n".join(policy.get("clauses", []))
        for policy in top_items
    ]
    return "\n".join(lines)


@tool
def check_policy(topic: str) -> str:
    """ look up internal delegation of authority and regulatory compliance tools """
    return search_policies_text(topic)


@tool
def calculate_financials(
    amount: float,
    expected_annual_benefit: float,
    project_years: int,
    discount_rate: float = 0.10,
) -> str:
    """ calculate exact DOA APPROVAL TIER , NPV (10% dicount) , ROI , PAYBACK MONTHS"""

    metrics = compute_financial_metrics(
        amount=amount,
        expected_annual_benefit=expected_annual_benefit,
        project_years=project_years,
    )

    doa_tier = get_doa_tier(amount)

    return json.dumps({"doa_tier": doa_tier, **metrics}, indent=2)


@tool
def search_web(query: str) -> str:
    """ search the web for vendor reputation , SaaS compliance , or marketing pricing """

    try:
        from ddgs import DDGS  # DUCKDUCKGO SEARCH

        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
        if not results:
            return "No results found for query: " + query

        formatted = [
            f"- {r.get('title', 'result')}: {r.get('body', '')} (URL: {r.get('href', '')})"
            for r in results
        ]
        return "\n".join(formatted)

    except Exception as e:
        return f"Error during web search: {str(e)}"
