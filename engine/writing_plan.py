"""Build the writing workflow for a full manuscript or selected sections."""

from .constants import MODULE_TITLES

DEFAULT_ORDER = (
    "methodology", "experiment-setup", "results-analysis", "component-analysis",
    "problem-definition", "related-work", "introduction", "conclusion", "abstract",
)
MANUSCRIPT_ORDER = (
    "abstract", "introduction", "methodology", "experiment-setup",
    "results-analysis", "component-analysis", "conclusion", "references", "appendix",
)
WRITING_PARTS = (*DEFAULT_ORDER, "section")


def writing_plan(parts: list[str], language: str, section_name: str | None = None) -> dict:
    full = not parts or parts == ["full"]
    if ("full" in parts and not full) or len(set(parts)) != len(parts):
        raise ValueError("Choose full or a list of distinct writing parts")
    if ("section" in parts) != bool(section_name and section_name.strip()):
        raise ValueError("Supply --section-name for a custom section")
    locale = 0 if language == "en" else 1
    needs_experiment_results = full or bool(
        {"results-analysis", "component-analysis"} & set(parts)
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
                "methodology": ["implementation fidelity", "numbered pseudocode and walkthrough"],
                "experiment-setup": ["benchmark, coverage, budget and metric definitions"],
                "results-analysis": ["complete-method comparisons", "group and comparator tables", "per-instance evidence"],
                "component-analysis": ["matched-budget component comparisons", "effects and limitations"],
            }.get(part, ["section purpose and traceable claims"]),
        })
    return {
        "scope": "full" if full else "selected",
        "before_writing": [
            "verify evidence and contribution scope",
            *(
                ["obtain local audited results, table inputs, comparison rules and provenance "
                 "from algorithm-research-lifecycle when it owns the study's experimental evidence"]
                if needs_experiment_results else []
            ),
            "plan sections and required displays",
        ],
        "draft_in_order": sections,
        "manuscript_order": list(MANUSCRIPT_ORDER) if full else None,
        "introduction_contains": ["problem-definition", "related-work"] if full else [],
        "after_writing": [
            "verify claims and displays",
            "assemble the manuscript and compile, render and inspect the requested PDF locally",
        ] if full else [
            "verify the selected text and its dependencies",
            "compile, render and inspect the selected output locally when PDF is requested",
        ],
    }
