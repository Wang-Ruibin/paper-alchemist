# Writing and reviewing pseudocode

## Decide which procedures to show

When a full paper, a methods section or a scoped revision presents the study's
own material algorithm, write its pseudocode and walkthrough as part of the
requested draft. Give the reader an overview of one complete execution. Add a
separate display for a central subroutine when its decisions are needed to
understand or reproduce the contribution. A formula, a short named operation or
a cross-reference can carry routine details. A diagram can show relationships
while the numbered display specifies the executable decisions. For an existing
method whose steps are unchanged, a precise reference and the study's verified
configuration may suffice. A formulation, proof or descriptive method can use
its natural form when it has no material procedure to display.

Plan each display against the current study's verified materials. Read the
actual invoked implementation or protocol when supplied. Trace the input,
initial state, choice and tie rules, acceptance, branch exits, update order,
stopping and return. Distinguish the current state, candidate, saved incumbent,
feasibility and search score. Identify shared state that a routine can change.
Use the underlying study facts to resolve disagreements with a draft. Ask only
about unresolved choices that change the procedure. Keep corpus examples as
presentation evidence.

## Write the lead-in, display and walkthrough

1. **Lead-in.** Refer to the algorithm by number or label in the prose before
   its display. Say what the procedure does, when it is invoked and what it
   returns or changes. Define essential symbols and refer to the controlling
   equations or relevant subsection by label.
2. **Display.** Use a descriptive caption, explicit inputs and outputs, numbered
   steps and visibly nested branches. Write short commands at the method's
   level of abstraction. Use concise, visible comments to explain why a guard
   exists, when a fallback applies, which quantity is preserved or how a
   subroutine changes state. Move long explanations to prose. Explain a
   material operation that cannot be understood from its name through nearby
   text, an equation or a referenced subroutine. Keep critical behavior in the
   executable steps, including early exits and preservation of any saved output.
3. **Walkthrough.** After the display, explain its meaningful lines or adjacent
   line ranges in execution order. Cover initialization, the main choices and
   updates, relevant alternative paths, and stopping and return, as applicable.
   Group mechanical lines with their parent loop or branch. Explain what each
   group accomplishes, what is passed forward, and why a non-obvious branch
   behaves differently. Distinguish guarantees established by a bound or
   proof from outcomes sought by a heuristic. Explain a new mechanism with a
   verified small example when the transition is otherwise hard to follow.

Use stable line labels where the LaTeX environment supports them. For example,
place `\label{line:scan-start}` on the numbered start line and use
`Lines~\ref{line:scan-start}--\ref{line:scan-end}` in prose. Check that labels
refer to rendered algorithm lines. For Markdown, give each display a unique
`**Algorithm 1. Descriptive title**` caption, use a `pseudocode` fence with
`Input:` and `Output:` above explicitly numbered steps, and refer to the
same algorithm number and lines in the prose. Use the target language for the
lead-in, interface and comments. Follow the venue and the existing template's
compatible LaTeX environments and avoid loading competing algorithm packages.

## Check the actual output

For a required display in a supported LaTeX or Markdown format, add
`--require-pseudocode` to the ordinary `audit-draft` call. Use the assembled
source or check the actual included files in their manuscript order. The
diagnostics identify detectable structure and references. Check coverage and
meaning yourself, including implicit changes made by helpers, alternate
paths, ties and how a deadline affects the returned result. Compare the
walkthrough with the displayed lines. For each new mechanism, follow one
normal path and one consequential boundary path when evidence permits.

Compile LaTeX when available and inspect every algorithm page. Verify legible
font size, line breaks, stable labels, the correct order of the lead-in and
walkthrough, and an intelligible break or split for long displays. When the
venue uses another format, apply the same checks to the displayed content
directly. Keep the verification notes outside the paper.

## Distill the presentation from papers

Inspect how original pages connect the algorithm display with the surrounding
text. Look in adjacent sections and appendices as well as the text extraction.
Record which routines receive displays, how inputs and outputs are written,
what comments clarify, how prose follows the numbered lines, and how formulas
or examples complete the explanation. Distinguish manuscript line numbers
from algorithm line numbers. Record inconsistent numbering or uncertain
glyphs as limits on the observation. A missing match in extracted text leaves
the status unresolved until the relevant source pages are checked.

For each reviewed methodology source, attach the optional
`algorithm_presentation` annotation to its existing semantic observation.
Supply `source_sha256`, then `status` (`present`, `absent-in-reviewed-scope`,
or `unresolved`), nonempty `locations` (PDF pages counted from one and display
identifiers, or source sections in other formats), and paraphrased `notes`.
Synthesize the observed patterns and exceptions in the methodology profile's
**Algorithm presentation** heading. Give the observed scope and confidence.
Separate each language's evidence from assistance. Keep source code, display
text and source PDFs out of shared guidance.
