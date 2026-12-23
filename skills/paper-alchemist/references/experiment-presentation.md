# Experimental results presentation

[简体中文](zh-CN/experiment-presentation.md)

## Distill the original displays

Review original tables, captions, notes, nearby prose and cited supplementary
tables. Resolve grouped headers and continued tables against the page layout.
For each display identify its question, row unit and grouping axes, comparator
columns or panels, metrics and denominators, summary level, treatment of
missing results, and the finding the prose draws from it. Distinguish individual
runs, configurations, instance classes and paired comparisons. A caption match
or mention count alone supplies no evidence about the table's contents.

For an experiment-setup or results-analysis observation, record
`experiment_presentation` with the document's `source_sha256`, review
`status` (`present`, `absent-in-reviewed-scope` or `unresolved`), nonempty
`locations` (page and table or section identifiers), and paraphrased `notes`.
When revisiting a source-backed legacy profile, use `review-plan --all` to
locate complete observations and update the affected modules through the
existing observation and synthesis workflow. An unavailable original page
leaves that display unresolved. Synthesize the reviewed patterns and their
limits under **Experimental results presentation**. Keep Chinese assistance
separate from directly observed evidence and omit raw reference tables.

## Plan tables before drafting

Use the study's evidence to inventory setup and coverage, full-method
comparison, per-comparator outcomes, component comparisons and detailed
supplementary results. Add focused improvement, failure, scalability or
sensitivity displays when these answer a stated question. Give each planned
display a label, evidence source, row and column units, inclusion rule, and
owning paragraph. Related displays can share a table when readers can locate
each comparison clearly.

Use a compact overview and a second level of detail. In clustered orienteering,
organize the team panels by fleet size and the single-vehicle panels by
benchmark family. Inside each panel, use the published instance class or base
graph and, where supported and useful, vertex or cluster size and budget
category. Keep only defined groups with known membership and denominators.
Use a method-pair view on each comparator's matched configurations. Include
an appendix or supplement with stable configuration identifiers and source
links for the instance-level results behind aggregates.

Give named methods distinct coverage and provenance. Keep published values,
reruns and reimplementations identifiable. Label raw times and any documented
hardware-normalized times, including the measured quantity and the shared
coverage. Keep best-of-runs comparisons, mean outcomes and single-run
attainment separate. For solver results identify feasible incumbents, verified
bounds and certified optima where supported. Explain timeouts, missing
results, rounding and tie conventions. Pair component arms under the
verified design and report the intervention, fixed conditions, counts and
direction by relevant group.

## Review the assembled manuscript

Read each table with the surrounding text covered. Give it a caption stating
the question, method or treatment, and benchmark. Expand shorthand or supply
a local key. Label which side wins, identify configuration and run counts,
give hit denominators, distinguish the mean of run means from the mean of
run maxima, and state time units and adjustment. Distinguish a mean of
per-instance minima from a single method's runtime. Use parallel columns on
matched samples for external comparisons. For ablations show the reference
arm, the changed factor and the matched effect, including reversals. Check
the final PDF for wrapping, legibility and table notes separated by page breaks.

Check that the planned rows, comparator panels and required details appear
in the actual table or linked supplement. Verify every aggregate against its
unit and denominator, including overlap counts and wins, ties and losses.
Read captions, footnotes and the first and substantive textual references.
Verify that the displayed contrasts support the written claims, including
ambiguous cases and adverse results. Keep claims requiring unresolved controls
or data in the research handoff and continue independently supported sections.
Use the existing fact-bound and semantic manuscript audits for final review.
