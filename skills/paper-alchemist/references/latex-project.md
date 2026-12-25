# Working with a LaTeX manuscript

[简体中文](zh-CN/latex-project.md)

## Choose the task

Identify the entry file from the build configuration and document class. Check which version the author wants, including review versus camera-ready mode. Preserve unrelated edits. If several roots are plausible, inspect their inputs before asking the author to choose.

| Request | Action and stopping point |
| --- | --- |
| Explain a result | Trace its definition, calls and evidence. Answer with file and line locations. Leave the project unchanged. |
| Review a submission | Verify applicable venue rules, anonymity, PDF metadata, acknowledgments, links, supplements and declarations. Give evidence and severity for each finding. Keep the review read-only. |
| Write a section | Follow the relevant section brief. Link each claim to a source or audited study result. Write only the requested portion. |
| Repair a build | Reproduce in a clean copy. Fix the earliest causal error in its owning source, rebuild and check for downstream regressions. Preserve equations, citations, page counters and required content. |
| Adjust layout | Check the required template and page limit. Inspect changed pages and neighbors for clipping, float order, equations, caption legibility, reading order and accidental blank pages. Preserve content and venue settings. |
| Synchronize a fact | Start from an authoritative value. Check abstract, displays, text, conclusion, highlights and supplements by identity. Never replace a string globally on the strength of spelling alone. |

## Inspect and compare

Run the installed entry point before editing, keeping the report outside the manuscript. A prior report records file hashes, referenced objects, citations, display mentions and baseline problems. Use matching extras on both passes. The example allows only the results file to change.

```bash
paper-alchemist check-latex main.tex --extra Highlights.txt --track "42" > ../before.json
paper-alchemist check-latex main.tex --extra Highlights.txt --track "42" --before ../before.json --allow results.tex --log main.log --pdf main.pdf
```

Repeat options for several files or phrases. Input paths and allowed paths are relative to the main file's folder. Log and prior report paths use the current directory. Keep reports private because matches include excerpts. Inspect matching phrases in context. For example, 42 wins out of 100 instances and 42 seconds per run are different facts. Compare dataset, fleet, method, seeds, stopping rule, unit, denominator and rounding before changing either one. Check related claims even if the same number is absent. For an out-of-scope consequence, identify the required change for the author. Send experimental discrepancies to [the research workflow](research-workflow.md).

## Verify delivery

Use --pdf for the current build. Review repeated reference prefixes and unresolved question marks on the reported pages. If the template already supplies the appendix name, remove the redundant prefix in the source and rebuild. Text extraction cannot replace visual inspection.

Exit 2 indicates an error such as missing input, broken reference, changed file outside scope or stale log. Address review items separately. Resolve newly introduced errors first and disclose pre-existing ones. Check each display's purpose, in-text discussion, numbering and source data. Distinguish reproducible errors from uncertain wording and author decisions. Avoid inferring authorship from prose style.

The static scan follows common literal commands, including table fragments. It cannot evaluate conditional branches, custom macros, all TeX search paths or semantic equivalence. Review the full source diff and untracked files as well. Never run untrusted build hooks. Use the approved local toolchain, verify the exit status and bibliography, and inspect the rendered PDF. For an archive, rebuild from the delivered contents in isolation and compare pages. Report unresolved limitations and follow the [draft evidence audit](draft-audit.md).

The workflow draws on [TexAgentBench's task families](https://github.com/xrh917/Texagent-aaai/tree/71670e9fb46f1612ae8c1a7092724989bc5f4890/skills/runtime). No benchmark runner or external service is required.
