#!/usr/bin/env python3
"""Scaffold a new gldoc documentation project and build it once.

  python3 new_doc.py <dir> --title "Payments Service" [options]

Options:
  --kind doc|slides|both   what to create (default: doc)
  --short TEXT             short title for page headers (default: the title)
  --subtitle TEXT          subtitle on the title page / slides (default: "Technical documentation")
  --author TEXT            author line (default: "<short title> maintainers"; ask the user)
  --audience TEXT          who reads it (title page + CLAUDE.md)
  --palette panel|neutral  colour palette (default: panel)
  --sampler                add the style-sampler appendix (every macro rendered; remove before shipping)
  --main NAME              main document file name without .tex (default: documentation)
  --baseline "Source|branch|commit|date"   first row of the verification baseline (repeatable)
  --no-build               skip the first build

Refuses to run unless TeX Live full is installed (scripts/check_texlive.sh), and
refuses to write into a non-empty directory. Prints the build report at the end.
"""
import argparse
import datetime as dt
import shutil
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
ASSETS = SKILL / "assets"
VERSION = (SKILL / "VERSION").read_text().strip()


def tex_escape(s):
    out = []
    for ch in s:
        out.append({
            "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
            "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
        }.get(ch, ch))
    return "".join(out)


def fill(text, values):
    for k, v in values.items():
        text = text.replace(f"@@{k}@@", v)
    left = [w for w in text.split("@@")[1::2] if w.isupper() and " " not in w]
    if left:
        raise SystemExit(f"new_doc: unfilled placeholders {sorted(set(left))}")
    return text


def main():
    ap = argparse.ArgumentParser(description="Scaffold an gldoc documentation project.")
    ap.add_argument("dir")
    ap.add_argument("--title", required=True)
    ap.add_argument("--kind", choices=["doc", "slides", "both"], default="doc")
    ap.add_argument("--short")
    ap.add_argument("--subtitle", default="Technical documentation")
    ap.add_argument("--author")
    ap.add_argument("--audience", default="Developers who maintain, extend or debug the system")
    ap.add_argument("--palette", choices=["panel", "neutral"], default="panel")
    ap.add_argument("--sampler", action="store_true")
    ap.add_argument("--main", default="documentation")
    ap.add_argument("--baseline", action="append", default=[])
    ap.add_argument("--no-build", action="store_true")
    a = ap.parse_args()

    bash = shutil.which("bash")
    if not bash:
        sys.exit("gldoc: cannot run, bash is not available to run the TeX Live full check")
    gate = subprocess.run([bash, str(SKILL / "scripts" / "check_texlive.sh"), "--quiet"])
    if gate.returncode != 0:
        sys.exit(1)

    dest = Path(a.dir).resolve()
    if dest.exists() and any(dest.iterdir()):
        sys.exit(f"new_doc: {dest} exists and is not empty; choose a new folder")
    want_doc = a.kind in ("doc", "both")
    want_slides = a.kind in ("slides", "both")

    today = dt.date.today()
    author = a.author or f"{a.short or a.title} maintainers"
    rows = []
    for b in a.baseline:
        parts = [p.strip() for p in b.split("|")] + ["---"] * 4
        src, branch, commit, date = parts[:4]
        rows.append(f"{tex_escape(src)} & \\code{{{branch}}} & \\code{{{commit}}} & {tex_escape(date)}\\\\")
    targets = ([a.main] if want_doc else []) + (["slides"] if want_slides else [])
    addon = "% Optional add-ons (your own style/*.tex files with project-specific kits) go here."
    files_md = []
    if want_doc:
        files_md += [
            f"| `{a.main}.tex` | Master file: class, `\\input{{preamble}}`, `\\part` pages, the `\\include{{chapters/...}}` list. Uncomment `\\includeonly` for fast partial builds |",
            "| `meta.tex` | Title, version, date, author, audience (shared with the slides) |",
            "| `preamble.tex` | `meta` → `style/gldoc-doc` → add-ons → this project's own macros |",
            "| `chapters/00-frontmatter.tex` | Title page, reading guide, verification baseline (`sec:baseline`), TOC/LOF/LOT |",
            "| `chapters/01-*.tex` | One file per chapter (map below) |",
            "| `chapters/A-glossary.tex`, `B-issues.tex`, `C-history.tex` | Glossary, known-issues register, revision history |",
        ]
        if a.sampler:
            files_md.append("| `chapters/Z-sampler.tex` | Style sampler (every macro). Remove its `\\include` before the document ships |")
    if want_slides:
        files_md += [
            "| `slides.tex` | The Beamer deck (`\\input{meta}`, `style/gldoc-slides`) |" if want_doc else
            "| `slides.tex`, `meta.tex` | The Beamer deck and its metadata |",
        ]
    outputs = " and ".join(f"`{t}.pdf`" for t in targets)

    values = {
        "TITLE": tex_escape(a.title), "SHORT": tex_escape(a.short or a.title),
        "SUBTITLE": tex_escape(a.subtitle), "AUTHOR": tex_escape(author),
        "AUDIENCE": tex_escape(a.audience), "DATE": f"{today.day} {today:%B %Y}",
        "ISODATE": today.isoformat(), "MAIN": a.main, "GLDOC_VERSION": VERSION,
        "PALETTE": a.palette, "ADDON": addon,
        "SAMPLER": "\\include{chapters/Z-sampler}  % style sampler: remove before shipping" if a.sampler else "",
        "BASELINE_ROW": "\n".join(rows) or "\\textit{Not verified yet} & --- & --- & ---\\\\",
        "TARGETS": " ".join(targets),
        "TITLE_MD": a.title, "SUBTITLE_MD": a.subtitle, "AUDIENCE_MD": a.audience,
        "OUTPUTS_MD": outputs, "FILES_MD": "".join(r + "\n" for r in files_md),
    }

    def put(rel, text):
        p = dest / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(fill(text, values), encoding="utf-8")

    def tpl(rel):
        return (ASSETS / rel).read_text(encoding="utf-8")

    dest.mkdir(parents=True, exist_ok=True)
    st = ASSETS / "style"
    (dest / "style").mkdir()
    shutil.copy(st / "palettes" / f"{a.palette}.tex", dest / "style" / "gldoc-palette.tex")
    shutil.copy(st / "gldoc-core.tex", dest / "style")
    if want_doc:
        shutil.copy(st / "gldoc-doc.tex", dest / "style")
    if want_slides:
        shutil.copy(st / "gldoc-slides.tex", dest / "style")

    put("meta.tex", tpl("template-doc/meta.tex"))
    if want_doc:
        put("preamble.tex", tpl("template-doc/preamble.tex"))
        put(f"{a.main}.tex", tpl("template-doc/main.tex"))
        for ch in sorted((ASSETS / "template-doc" / "chapters").glob("*.tex")):
            put(f"chapters/{ch.name}", ch.read_text(encoding="utf-8"))
        if a.sampler:
            put("chapters/Z-sampler.tex", tpl("sampler/Z-sampler.tex"))
    if want_slides:
        put("slides.tex", tpl("template-slides/slides.tex"))
    put("tools/build.sh", tpl("tools/build.sh"))
    put("tools/check_tex.py", tpl("tools/check_tex.py"))
    shutil.copy(SKILL / "scripts" / "check_texlive.sh", dest / "tools" / "check_texlive.sh")
    for f in ("build.sh", "check_tex.py", "check_texlive.sh"):
        (dest / "tools" / f).chmod(0o755)
    put("CLAUDE.md", tpl("CLAUDE.template.md"))
    put(".gitignore", tpl("gitignore"))

    print(f"new_doc: scaffolded {dest} (gldoc {VERSION}, {a.kind}, palette {a.palette}"
          f"{', sampler' if a.sampler else ''})", flush=True)
    if a.no_build:
        return 0
    r = subprocess.run([bash, str(dest / "tools" / "build.sh")], cwd=dest)
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
