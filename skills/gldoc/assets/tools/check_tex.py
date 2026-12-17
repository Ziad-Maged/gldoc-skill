#!/usr/bin/env python3
"""Lint an gldoc project for problems pdflatex reports badly or not at all.

Scans every .tex file of the project (root, style/, chapters/ and any other folder
except build/ and generated/). Checks:
  1. \\code{} / \\env{} / \\ixc{} arguments with non-ASCII, '#' or a backslash
     (they are url-based: Unicode is garbled, macros and # print literally).
  2. FontAwesome icons (\\faXxx) that fontawesome5 does not define and that have no
     \\providecommand alias in style/ or preamble.tex ("-alt" icons need \\faIcon aliases).
  3. Duplicate \\label{} keys.
  4. \\issue{ID} without a matching \\issuelabel{ID} row in the known-issues register.
  5. Pills or \\issue tags inside \\part/\\chapter/\\section titles (they break the TOC and bookmarks).
Exit status 1 if anything is found. Usage: python3 tools/check_tex.py
"""
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {"build", "generated", ".git"}
paths = [p for p in sorted(ROOT.rglob("*.tex")) if not (set(p.relative_to(ROOT).parts[:-1]) & SKIP)]
files = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in paths}
problems = []


def strip_comments(text):
    return re.sub(r"(?<!\\)%.*", "", text)


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def braced_arg(text, open_pos):
    depth = 0
    for j in range(open_pos, len(text)):
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        if depth == 0:
            return text[open_pos + 1:j]
    return text[open_pos + 1:]


style_files = {n: t for n, t in files.items() if n.startswith("style/")}

# 1. url-based macros
for name, text in files.items():
    if name in style_files:
        continue
    body = strip_comments(text)
    for m in re.finditer(r"\\(code|env|ixc)\{", body):
        arg = braced_arg(body, m.end() - 1)
        bad = sorted({ch for ch in arg if ord(ch) > 127})
        where = f"{name}:{line_of(body, m.start())}"
        if bad:
            problems.append(f"{where}: non-ASCII {bad} inside \\{m.group(1)}{{{arg[:50]}}}")
        if "#" in arg:
            problems.append(f"{where}: '#' inside \\{m.group(1)}{{{arg[:50]}}} (write the text without it)")
        if "\\" in arg:
            problems.append(f"{where}: backslash inside \\{m.group(1)}{{{arg[:50]}}} prints literally "
                            f"(use {{\\ttfamily ...}} or \\lstinline[style=base]!...!)")

# 2. unknown icons
try:
    sty = subprocess.run(["kpsewhich", "fontawesome5.sty"], capture_output=True, text=True).stdout.strip()
    mapping = (Path(sty).parent / "fontawesome5-mapping.def").read_text()
except Exception:
    mapping = None
if mapping is not None:
    alias_src = "".join(style_files.values()) + files.get("preamble.tex", "")
    aliases = set(re.findall(r"\\(?:provide|new)command\{(\\fa[A-Za-z]+)\}", alias_src))
    for name, text in files.items():
        for icon in sorted(set(re.findall(r"\\fa[A-Z][A-Za-z]+", strip_comments(text)))):
            if icon != r"\faIcon" and "{" + icon + "}" not in mapping and icon not in aliases:
                problems.append(f"{name}: icon {icon} is not defined by fontawesome5 (add a \\faIcon alias)")
else:
    print("check_tex: fontawesome5 mapping not found, icon check skipped")

# 3. duplicate labels (labels built from macro parameters are skipped)
labels = Counter()
for name, text in files.items():
    for m in re.finditer(r"\\label\{([^}#]+)\}", strip_comments(text)):
        labels[m.group(1)] += 1
for lab, n in labels.items():
    if n > 1:
        problems.append(f"duplicate \\label{{{lab}}} ({n}x)")

# 4. issue references
defined, used = set(), set()
for name, text in files.items():
    body = strip_comments(text)
    defined |= set(re.findall(r"\\issuelabel\{([A-Z]+-\d+)\}", body))
    used |= set(re.findall(r"\\issue\{([A-Z]+-\d+)\}", body))
for iss in sorted(used - defined):
    problems.append(f"\\issue{{{iss}}} has no \\issuelabel row in the known-issues register")

# 5. pills in headings
pillish = re.compile(r"\\(pill|issue|wfnum|LOW|MEDIUM|HIGH|CRITICAL|DONE|INPROGRESS|NOTSTARTED|TOCONFIRM|m(GET|POST|PUT|PATCH|DELETE))\b")
for name, text in files.items():
    if name in style_files:
        continue
    body = strip_comments(text)
    for m in re.finditer(r"\\(part|chapter|section|subsection|subsubsection)\*?(\[[^\]]*\])?\{", body):
        arg = braced_arg(body, m.end() - 1)
        if pillish.search(arg):
            problems.append(f"{name}:{line_of(body, m.start())}: pill/issue tag inside a \\{m.group(1)} title")

for p in dict.fromkeys(problems):
    print("check_tex:", p)
print(f"check_tex: {len(set(problems))} problem(s), {len(defined)} issue(s) in the register, {len(used)} referenced")
sys.exit(1 if problems else 0)
