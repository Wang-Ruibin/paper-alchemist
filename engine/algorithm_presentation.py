"""Structural diagnostics for the algorithm displays used in a manuscript."""

from __future__ import annotations

import re
from typing import Any


_BLOCK = re.compile(
    r"\\begin\s*\{(?P<tex>algorithm\*?|algorithm2e|algorithmic)\}"
    r"(?P<tex_body>.*?)\\end\s*\{(?P=tex)\}"
    r"|^[ \t]{0,3}(?P<fence>`{3,}|~{3,})(?P<info>[^\n]*)\n"
    r"(?P<md_body>.*?)^[ \t]{0,3}(?P=fence)[ \t]*$", re.M | re.S,
)
_HEADING = re.compile(r"^\s*#{1,6}[ \t]|\\(?:sub)*section\*?\s*\{", re.M)
_LABEL = re.compile(r"\\label\s*\{([^{}]+)\}")
_REF = r"\\(?:auto|C|c|line)?ref\*?\s*\{([^{}]+)\}"
_ALGORITHMIC = re.compile(r"\\begin\s*\{algorithmic\}(?:\s*\[(\d+)\])?")
_ALGORITHMIC_STEP = re.compile(
    r"\\(?:label\s*\{([^{}]+)\}|(?:State|If|ElsIf|Else|For|ForAll|While|Loop|Repeat|Until|"
    r"EndIf|EndFor|EndWhile|EndLoop|Procedure|EndProcedure|Function|EndFunction)\b)", re.I,
)
_CAPTION = re.compile(r"^[ \t]*(?:\*\*|__)?(?:Algorithm[ \t]+(\d+)|算法[ \t]*(\d+))[.:：][^\n]+", re.M | re.I)
_COMMENT = re.compile(r"\\(?:Comment|tcp|tcc)\b|(?:^|[ \t])(?:\#|//|▷|/\*)[ \t]*\S", re.M)
_MD_LINE = re.compile(r"^[ \t]*(\d+)[.:)][ \t]+[^\s]", re.M)
_LOCATOR = rf"(?:{_REF}|(\d+)(?!\w|\.\d|\s*(?:%|percent\b)))"
_LINE_RANGE = re.compile(
    rf"(?:\b(?:line(?:s)?|ll\.)[\s~]+|第[\s~]*){_LOCATOR}"
    rf"(?:[\s~]*(?:-{{1,3}}|[–—−至到])[\s~]*{_LOCATOR})?(?:[\s~]*行)?", re.I,
)
_TEX_COMMENT = re.compile(r"(?<!\\)%[^\n]*")


def check_algorithm_presentation(text: str, required: bool = False) -> tuple[dict, list[dict], str]:
    """Return block diagnostics and a text view with layout locators masked."""
    source = text
    if re.search(r"\\(?:documentclass|begin\s*\{algorithm)", text):
        source = _TEX_COMMENT.sub(lambda match: " " * len(match.group()), text)
    matches = list(_BLOCK.finditer(source))
    blocks = []
    issues = []
    masks: list[tuple[int, int]] = []
    severity = "error" if required else "review"
    for index, match in enumerate(matches):
        if match["fence"] and match["info"].strip().casefold() not in {"pseudocode", "algorithm"}:
            continue
        left = matches[index - 1].end() if index else 0
        right = matches[index + 1].start() if index + 1 < len(matches) else len(source)
        before = _HEADING.split(source[left:match.start()])[-1]
        after = _HEADING.split(source[match.end():right], maxsplit=1)[0]
        metadata = _display_metadata(match, before, source)
        line_labels = metadata.pop("line_labels")
        locators = []
        for anchor in _LINE_RANGE.finditer(after):
            if not all(value is None or value in line_labels for value in (anchor[1], anchor[3])):
                continue
            first_line = int(anchor[2]) if anchor[2] else line_labels.get(anchor[1])
            last_line = int(anchor[4]) if anchor[4] else line_labels.get(anchor[3])
            if first_line is not None and last_line is not None and first_line > last_line:
                continue
            maximum = metadata["numbered_lines"]
            if any(value is not None and (value < 1 or (maximum is not None and value > maximum))
                   for value in (first_line, last_line)):
                continue
            locators.append(anchor.group())
            masks.append((match.end() + anchor.start(), match.end() + anchor.end()))
        block: dict[str, Any] = {"index": len(blocks) + 1, "offset": match.start(),
                                 **metadata, "line_references_after": locators}
        blocks.append(block)
        for ok, code, message in (
            (block["caption"], "pseudocode-caption", "Give this algorithm a descriptive caption."),
            (block["numbered"], "pseudocode-line-numbering", "Number the algorithm steps."),
            (block["input"] and block["output"], "pseudocode-interface", "Declare the algorithm's inputs and outputs."),
            (block["comments"], "pseudocode-comments", "Add visible comments for non-obvious steps, decisions or invariants."),
            (block["introduced"], "pseudocode-introduction", "Introduce this algorithm by reference in the text before its display."),
            (locators, "pseudocode-line-guide", "Explain the algorithm after its display using valid line or line-range references."),
        ):
            if not ok:
                issues.append({"code": code, "message": message, "severity": severity,
                               "offset": match.start(), "algorithm": block["index"]})
        if match["tex"]:
            for opening in _ALGORITHMIC.finditer(match.group()):
                if opening[1] is not None:
                    masks.append((match.start() + opening.start(), match.start() + opening.end()))
        else:
            for row in _MD_LINE.finditer(match["md_body"]):
                masks.append(tuple(match.start("md_body") + p for p in row.span(1)))
            number = block["name"]
            if number:
                name = rf"(?:\bAlgorithm[ \t]+|算法[ \t]*){number}(?!\d|\.\d)"
                for anchor in re.finditer(name, source[left:right], re.I):
                    masks.append((left + anchor.end() - len(number), left + anchor.end()))
    if required and not blocks:
        issues.append({"code": "missing-pseudocode", "severity": "error", "message":
                       "Include the main procedure as numbered pseudocode. This check recognizes standard LaTeX algorithm displays and Markdown pseudocode fences."})
    view = list(text) if masks else None
    if view is not None:
        for start, end in masks:
            view[start:end] = " " * (end - start)
    return {"required": required, "blocks": blocks}, issues, "".join(view) if view is not None else text


def _display_metadata(match: re.Match, before: str, source: str) -> dict:
    if match["tex"]:
        body = match["tex_body"]
        inner = _ALGORITHMIC.search(body)
        numbered = bool(
            inner and inner[1] == "1"
            or re.search(r"\\begin\s*\{algorithmic\}\s*\[1\]", match.group())
            or re.search(r"\\(?:LinesNumbered|nl)\b", body)
            or re.search(r"\\usepackage\s*\[[^\]]*\blinesnumbered[^\]]*\]\s*\{algorithm2e\}", source)
            or re.search(r"\\LinesNumbered\b", source[:match.start()])
        )
        # For a floating algorithm, put its label before the first executable step.
        header = body[:inner.start()] if inner else body
        label = _LABEL.search(header)
        name = label[1] if label else None
        line_labels = dict.fromkeys(set(_LABEL.findall(body)) - {name})
        caption = bool(re.search(r"\\caption(?:of\s*\{algorithm\})?\s*(?:\[[^\]]*\]\s*)?\{\s*[^}\s]", body))
        introduced = bool(name and name in re.findall(_REF, before))
        input_present = bool(re.search(r"\\(?:Require|REQUIRE|KwIn|KwInput|KwData|Input)\b", body))
        output_present = bool(re.search(r"\\(?:Ensure|ENSURE|KwOut|KwOutput|KwResult|Output)\b", body))
        count = None
        if (inner or match["tex"] == "algorithmic") and not re.search(r"\bnoend\b|\\algtext\*", source):
            steps = body[inner.end():].partition(r"\end{algorithmic}")[0] if inner else body
            step_number = 0
            for step in _ALGORITHMIC_STEP.finditer(steps):
                if step[1] in line_labels:
                    line_labels[step[1]] = step_number
                elif not step[1]:
                    step_number += 1
            count = step_number or None
    else:
        body = match["md_body"]
        candidates = list(_CAPTION.finditer(before))
        caption = bool(candidates and not before[candidates[-1].end():].strip())
        name = (candidates[-1][1] or candidates[-1][2]) if caption else None
        introduced = bool(name and re.search(rf"(?:\bAlgorithm[ \t]+|算法[ \t]*){name}(?!\d|\.\d)",
                                             before[:candidates[-1].start()], re.I))
        line_labels = {}
        numbers = [int(value) for value in _MD_LINE.findall(body)]
        numbered = bool(numbers) and numbers == list(range(1, len(numbers) + 1))
        count = len(numbers)
        input_present = bool(re.search(r"^[ \t]*(?:Inputs?|输入)\s*[:：]", body, re.M | re.I))
        output_present = bool(re.search(r"^[ \t]*(?:Outputs?|输出)\s*[:：]", body, re.M | re.I))
    return {"format": "latex" if match["tex"] else "markdown", "name": name,
            "caption": caption, "introduced": introduced, "input": input_present, "output": output_present,
            "numbered": numbered, "numbered_lines": count, "comments": len(_COMMENT.findall(body)),
            "line_labels": line_labels}
