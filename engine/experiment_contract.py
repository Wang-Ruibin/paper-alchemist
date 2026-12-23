"""Compare the approved design with research-side audit summaries before writing."""

from __future__ import annotations

import re

ACTION = (
    "Pause dependent claims and invoke algorithm-research-lifecycle now. Reuse the project request ID. "
    "Recover compliant audited records or run authorized matched supplements for invalid or missing cells. "
    "Recheck the returned evidence before resuming the same draft. Never fix a protocol failure with prose."
)
FIELDS = ("baseline", "budget_sha256", "cases_sha256", "seeds_sha256", "rules_sha256", "runs")


def experiment_gate(context: dict, *, required: bool = False) -> dict:
    """Check declared metadata only. The host must independently check the files and execute the handoff."""
    research = context.get("research")
    empirical = isinstance(research, dict) and bool(research.get("experiments"))
    if "experiment_contract" not in context and not (required or empirical):
        return {"status": "unassessed"}
    contract = context.get("experiment_contract")
    if not isinstance(contract, dict):
        contract = {}
    expected = contract.get("expected")
    observed = contract.get("observed")
    gaps = []
    if not isinstance(expected, dict) or not expected:
        gaps.append({"field": "expected", "reason": "missing approved experiment design"})
        expected = {}
    if not isinstance(observed, dict):
        observed = {}
    for arm, design in expected.items():
        if not isinstance(arm, str) or not arm.strip() or not isinstance(design, dict):
            gaps.append({"field": "expected", "reason": "invalid arm or design"})
            continue
        audit = observed.get(arm)
        if not isinstance(audit, dict):
            gaps.append({"arm": arm, "reason": "missing audited arm"})
            continue
        for field in FIELDS:
            value = design.get(field)
            if field == "runs":
                valid = type(value) is int and value > 0
            elif field == "baseline":
                valid = isinstance(value, str) and bool(value.strip())
            else:
                valid = isinstance(value, str) and bool(re.fullmatch("[0-9a-f]{64}", value))
            if not valid or type(value) is not type(audit.get(field)) or value != audit.get(field):
                gaps.append({"arm": arm, "field": field, "expected": value, "observed": audit.get(field)})
        for flag in ("audited", "complete", "feasible", "timing_valid"):
            if audit.get(flag) is not True:
                gaps.append({"arm": arm, "field": flag, "reason": "not verified"})
    for arm in observed.keys() - expected.keys():
        gaps.append({"arm": arm, "reason": "outside approved design"})
    if gaps:
        return {"status": "blocked", "owner": "algorithm-research-lifecycle",
                "request": contract.get("request"), "gaps": gaps, "action": ACTION}
    return {"status": "matched", "scope": "Declared protocol metadata only"}

