"""Build the writing workflow for a full manuscript or selected sections."""

from .constants import MODULE_TITLES
from .experiment_contract import ACTION

DEFAULT_ORDER = (
    "methodology", "experiment-setup", "results-analysis", "component-analysis",
    "problem-definition", "related-work", "introduction", "conclusion", "abstract",
)
MANUSCRIPT_ORDER = (
    "abstract", "introduction", "methodology", "experiment-setup",
    "results-analysis", "component-analysis", "conclusion", "references", "appendix",
)
WRITING_PARTS = (*DEFAULT_ORDER, "section")
PRIOR_ART_CHECK = (
    "Compare same-problem methods, related problems and analogous mechanisms in other problems. "
    "Attribute prior uses and limit contributions to supported differences and findings."
)
TABLE_CHECK = (
    "Read each table in isolation: purpose, row unit, comparator, metric definitions, "
    "denominators, time units, missing values and direction of comparisons."
)


def writing_plan(parts: list[str], language: str, section_name: str | None = None) -> dict:
    full = not parts or parts == ["full"]
    if ("full" in parts and not full) or len(set(parts)) != len(parts):
        raise ValueError("Choose full or a list of distinct writing parts")
    if ("section" in parts) != bool(section_name and section_name.strip()):
        raise ValueError("Supply --section-name for a custom section")
    locale = 0 if language == "en" else 1
    needs_experiment_results = full or bool(
        {"experiment-setup", "results-analysis", "component-analysis", "abstract", "conclusion", "section"} & set(parts)
    )
    sections = []
    for part in DEFAULT_ORDER if full else parts:
        if part == "component-analysis":
            title = ("Component analysis", "组件分析")[locale]
            module = "results-analysis"
        elif part == "section":
            title = section_name.strip()
            module = "section"
        else:
            title = MODULE_TITLES[part][locale]
            module = part
        sections.append({
            "part": part,
            "title": title,
            "brief_module": module,
            "section_name": title if part == "section" else None,
            "checks": {
                "introduction": [PRIOR_ART_CHECK, "explain the model with a checked worked figure where useful"],
                "related-work": [PRIOR_ART_CHECK],
                "problem-definition": ["check the example, objective and feasibility against the model"],
                "methodology": [PRIOR_ART_CHECK, "implementation fidelity", "numbered pseudocode and walkthrough"],
                "experiment-setup": ["benchmark, coverage, budget and metric definitions", TABLE_CHECK],
                "results-analysis": ["complete-method comparisons", "group and comparator tables", "per-instance evidence", TABLE_CHECK],
                "component-analysis": ["matched-budget component comparisons", "effects and limitations", TABLE_CHECK],
            }.get(part, ["section purpose and traceable claims"]),
        })
    return {
        "scope": "full" if full else "selected",
        "before_writing": [
            "For an existing LaTeX project, run check-latex before editing. Identify the entry, "
            "owning files, protected content and linked claims.",
            "verify evidence and contribution scope",
            *(
                ["obtain local audited results, table inputs, comparison rules and provenance "
                 "from algorithm-research-lifecycle when it owns the study's experimental evidence. Compare each arm against the current experiment_contract. On mismatch: " + ACTION]
                if needs_experiment_results else []
            ),
            "plan sections and required displays",
        ],
        "draft_in_order": sections,
        "manuscript_order": list(MANUSCRIPT_ORDER) if full else None,
        "introduction_contains": ["problem-definition", "related-work"] if full else [],
        "after_writing": [
            "verify claims and displays",
            "Repeat check-latex with the final log, --pdf and original scope. Resolve stale references, "
            "review every tracked occurrence and rebuild the actual delivery package.",
            "assemble the manuscript and compile, render and inspect the requested PDF locally",
        ] if full else [
            "verify the selected text and its dependencies",
            "Compare check-latex reports against the authorized files. Flag dependent claims "
            "outside scope for review without rewriting them.",
            "compile, render and inspect the selected output locally when PDF is requested",
        ],
    }
