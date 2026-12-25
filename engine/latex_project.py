"""Read-only inspection of explicit LaTeX sources, dependencies and revision scope."""

from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import re

# Keep offsets and line numbers stable. Do not execute TeX or expand arbitrary macros.
_LITERAL = re.compile(
    r"\\(?:%|\\)|%[^\n]*|\\verb\*?([^\w\s])([^\n]*?)\1|"
    r"\\begin\{(verbatim\*?|Verbatim|lstlisting|minted|comment)\}.*?\\end\{\3\}", re.S)
_COMMAND = re.compile(
    r"\\(input|include|subfile|tableinput|includegraphics|bibliography|addbibresource|"
    r"label|(?:eq|auto|page|name|[cC])?ref|(?:[Cc]ite\w*|nocite|parencite|textcite|autocite)|"
    r"bibitem|graphicspath|includeonly)\b\*?\s*(?:\[[^\]]*\]\s*)*"
    r"(?:\{([^{}]*)\}|([^\s{}]+)|(?=\{\{))")
_ENTRY = re.compile(r"(?im)^\s*@(?!(?:string|preamble|comment)\b)\w+\s*[{(]\s*([^,\s]+)\s*,")
_DISPLAY = re.compile(r"\\begin\{(table\*?|figure\*?|algorithm\*?|longtable)\}(.*?)\\end\{\1\}", re.S)
_GRAPHICS = re.compile(r"\\graphicspath\s*\{((?:\s*\{[^{}]*\}\s*)+)\}")
_LOG_ERROR = re.compile(r"^!|undefined (?:references|citations)|(?:Reference|Citation).*undefined|"
                        r"multiply defined|Missing character:|Emergency stop|Fatal error|"
                        r"File .*not found|Please .*run Biber|Rerun to get cross-references", re.I)
_LOG_LAYOUT = re.compile(r"Overfull \\[hv]box|Float too large|Too many unprocessed floats", re.I)


def _clean(text):
    return _LITERAL.sub(lambda m: m[0] if m[0] == r"\%"
                        else re.sub(r"[^\n]", " ", m[0]), text)


def check_latex(main: Path, *, before=None, allow=(), track=(), extra=(), log=None, pdf=None):
    main = main.resolve()
    if log is not None and not log.is_file():
        raise ValueError("Missing build log")
    if not main.is_file() or main.suffix.lower() != ".tex":
        raise ValueError("Supply the manuscript's existing .tex entry file")
    root = main.parent
    if allow and before is None:
        raise ValueError("--allow requires a prior report via --before")
    if any(not item.strip() for item in track):
        raise ValueError("Tracked text cannot be empty")
    files, edges, issues, matches = {}, [], [], []
    definitions = {"label": defaultdict(list), "citation": defaultdict(list)}
    uses = []
    active, stack = set(), set()
    displays, graphics = [], []
    latest = 0

    def issue(code, location, detail, level="error"):
        issues.append(dict(code=code, severity=level, **location, detail=detail))

    def local(value):
        path = (root / value).resolve()
        if not path.is_relative_to(root):
            raise ValueError("Path outside the manuscript root")
        return path

    def name(path):
        return path.relative_to(root).as_posix()

    def record(path):
        nonlocal latest
        info = path.stat()
        if not path.is_file() or info.st_size > 128 * 1024 * 1024:
            raise ValueError("Expected a regular manuscript file up to 128 MiB")
        latest = max(latest, info.st_mtime_ns)
        data = path.read_bytes()
        files[name(path)] = sha256(data).hexdigest()
        return data

    def locate(text, path, pos):
        return {"file": name(path), "line": text.count("\n", 0, pos)+1}

    def scan(path, kind, source):
        key = name(path)
        if len(stack) >= 80:
            issue("nesting-limit", source, key)
            return
        if key in stack:
            issue("input-cycle", source, key)
            return
        if key in active:
            if kind == "tex":
                issue("repeated-input", source, key, "review")
            return
        active.add(key)
        data = record(path)
        if kind == "asset":
            return
        text = data.decode("utf-8-sig")
        if kind == "tex":
            text = _clean(text)
        for phrase in track:
            pattern = re.escape(phrase)
            if phrase[0].isdigit():
                pattern = r"(?<!\d)" + pattern
            if phrase[-1].isdigit():
                pattern += r"(?!\d)"
            for match in re.finditer(pattern, text):
                left = text.rfind("\n", 0, match.start())+1
                right = text.find("\n", match.end())
                matches.append(dict(**locate(text, path, match.start()), phrase=phrase,
                                    context=text[max(left, match.start()-80):
                                                 min(len(text) if right < 0 else right, match.end()+80)]))
        if kind == "bib":
            for match in _ENTRY.finditer(text):
                definitions["citation"][match[1]].append(locate(text, path, match.start(1)))
            return
        if kind != "tex":
            return
        for block in _DISPLAY.finditer(text):
            caption = re.search(r"\\caption\b", block[2])
            anchor = re.search(r"\\label\s*\{([^{}]+)\}", block[2][caption.end():]) if caption else None
            displays.append(dict(**locate(text, path, block.start()), kind=block[1],
                                 caption=bool(caption), label=anchor[1] if anchor else None))
        stack.add(key)
        for match in _COMMAND.finditer(text):
            cmd, braced, plain = match.groups()
            arg = (braced or plain or "").strip()
            here = locate(text, path, match.start())
            if cmd == "graphicspath":
                folders = _GRAPHICS.match(text, match.start())
                if folders:
                    graphics[:] = re.findall(r"\{([^{}]*)\}", folders[1])
                    continue
            if cmd in ("graphicspath", "includeonly") or not arg or any(c in arg for c in "\\#$"):
                issue("dynamic-command", here, match[0][:140], "review")
                continue
            if cmd in ("label", "bibitem"):
                definitions["label" if cmd == "label" else "citation"][arg].append(here)
            elif cmd.endswith("ref") or "cite" in cmd.lower():
                category = "label" if cmd.endswith("ref") else "citation"
                for item in arg.split(","):
                    if item.strip() != "*":
                        uses.append(dict(**here, kind=category, key=item.strip()))
            else:
                dep = ("asset" if cmd == "includegraphics" else
                       "bib" if cmd in ("bibliography", "addbibresource") else "tex")
                for item in arg.split(",") if dep == "bib" else [arg]:
                    try:
                        target = local(item.strip())
                        suffixes = {"asset": (".pdf", ".png", ".jpg", ".jpeg", ".eps"),
                                    "tex": (".tex",), "bib": (".bib",)}[dep]
                        choices = [target] if target.is_file() else [
                            local(str(target)+suffix) for suffix in suffixes]
                    except (ValueError, OSError, RuntimeError):
                        issue("unsafe-input", here, item)
                        continue
                    if dep == "asset" and not any(c.is_file() for c in choices):
                        for folder in graphics:
                            try:
                                other = local(Path(folder) / item.strip())
                                choices += [other] if other.is_file() else [
                                    local(str(other)+suffix) for suffix in suffixes]
                            except (ValueError, OSError, RuntimeError):
                                issue("unsafe-input", here, folder)
                    found = [candidate for candidate in choices if candidate.is_file()]
                    if not found:
                        issue("missing-input", here, item)
                        continue
                    if len(found) > 1:
                        issue("ambiguous-input", here, item, "review")
                    edges.append(dict(**here, command=cmd, target=name(found[0])))
                    scan(found[0], dep, here)
        stack.remove(key)

    scan(main, "tex", {"file": main.name, "line": 1})
    build_time = latest
    for item in extra:
        path = local(item)
        if not path.is_file():
            raise ValueError("Missing extra manuscript file: " + item)
        scan(path, "extra", {})
    for kind, mapping in definitions.items():
        for key, places in mapping.items():
            for where in places[1:]:
                issue("duplicate-"+kind, where, {"key": key, "first": places[0]})
    for use in uses:
        use["owners"] = definitions[use["kind"]].get(use["key"], [])
        if not use["owners"]:
            issue("unresolved-"+use["kind"], {"file": use["file"], "line": use["line"]}, use["key"])
    for obj in displays:
        where = {"file": obj["file"], "line": obj["line"]}
        obj["mentions"] = [{"file": u["file"], "line": u["line"]} for u in uses
                           if u["kind"] == "label" and u["key"] == obj["label"]]
        if not obj["caption"]:
            issue("missing-caption", where, obj["kind"], "review")
        elif not obj["label"]:
            issue("missing-display-label", where, obj["kind"], "review")
        elif not obj["mentions"]:
            issue("unmentioned-display", where, obj["label"], "review")

    if log is not None:
        if log.stat().st_mtime_ns < build_time:
            issue("stale-log", {"file": log.name}, "An input is newer than the log")
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
        for number, line in enumerate(lines, 1):
            where = {"file": log.name, "line": number}
            if _LOG_ERROR.search(line):
                issue("build-error", where, line[:250])
            elif _LOG_LAYOUT.search(line):
                issue("layout-warning", where, line[:250], "review")
        if not any("Output written on " in line for line in lines):
            issue("unconfirmed-output", {"file": log.name}, "Check process exit and final output", "review")

    page_count = None
    if pdf is not None:
        from pypdf import PdfReader
        from pypdf.errors import PyPdfError

        if not pdf.is_file():
            raise ValueError("Missing compiled PDF")
        if pdf.stat().st_mtime_ns < build_time:
            issue("stale-pdf", {"file": pdf.name}, "An input is newer than the PDF")
        repeated = re.compile(
            r"\b(Appendix|Section|Table|Figure|Algorithm|Equation|Chapter)\s+\1"
            r"\s+(?:[A-Z]\b|\d+|[IVXLCDM]+\b)", re.I)
        try:
            with pdf.open("rb") as stream:
                pages = PdfReader(stream).pages
                page_count = len(pages)
                if not page_count:
                    issue("empty-pdf", {"file": pdf.name}, "No pages")
                for number, page in enumerate(pages, 1):
                    visible = " ".join((page.extract_text() or "").split())
                    where = {"file": pdf.name, "page": number}
                    if not visible:
                        issue("no-page-text", where, "Inspect this page visually", "review")
                    for hit in repeated.finditer(visible):
                        issue("duplicate-reference-prefix", where, hit[0], "review")
                    if "??" in visible:
                        issue("possible-unresolved-reference", where, "Check visible ?? marks", "review")
        except (OSError, PyPdfError) as exc:
            raise ValueError("Cannot inspect the supplied PDF") from exc

    changed, revisit = [], set()
    if before is not None:
        if (not isinstance(before, dict) or before.get("entry") != main.name
                or not isinstance(before.get("files"), dict) or main.name not in before["files"]):
            raise ValueError("Expected a prior check-latex report for the same entry")
        if not isinstance(before.get("issues"), list) or not all(
                isinstance(i, dict) for i in before["issues"]):
            raise ValueError("Invalid prior issues")
        # Line numbers may shift when an earlier paragraph changes.
        def signature(i):
            return i.get("code"), i.get("file"), str(i.get("detail"))
        prior = Counter(signature(i) for i in before["issues"])
        for issue_row in issues:
            sig = signature(issue_row)
            issue_row["new"] = prior[sig] == 0
            if prior[sig]:
                prior[sig] -= 1
        allowed = {name(local(item)) for item in allow}
        old = before["files"]
        changed = sorted(k for k in set(files) | set(old) if files.get(k) != old.get(k))
        for key in changed:
            if key not in allowed:
                issue("outside-edit-scope", {"file": key, "new": True}, "Changed content or dependency membership")
        # A table fragment can affect its owning section and readers of that section's labels.
        affected = set(changed)
        while True:
            parents = {edge["file"] for edge in edges if edge["target"] in affected}
            if parents <= affected:
                break
            affected.update(parents)
        revisit.update(affected - set(changed))
        for use in uses:
            if any(owner["file"] in affected for owner in use["owners"]):
                revisit.add(use["file"])
    return dict(entry=main.name, files=files, displays=displays, dependencies=edges, references=uses,
                changed=changed, revisit=sorted(revisit), candidates=matches, issues=issues,
                checks_pass=not any(i["severity"] == "error" for i in issues),
                log_checked=log is not None, pdf_pages=page_count,
                limitations="Static literal dependencies plus named extras only. Confirm macro expansion, "
                            "fact identity, untouched files, build success and rendered pages separately.")
