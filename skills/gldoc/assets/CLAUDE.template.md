# @@TITLE_MD@@

@@SUBTITLE_MD@@, typeset in LaTeX with the **gldoc** house style as @@OUTPUTS_MD@@.
- **Audience:** @@AUDIENCE_MD@@
- **Style:** gldoc @@GLDOC_VERSION@@, palette `@@PALETTE@@`. `style/` is a copy of the skill's style files: fix the style in the skill and re-copy, don't fork it here. Visual-first: every concept gets a figure.
- **Status (@@ISODATE@@): v0.1, scaffolded.** Nothing verified yet.

---

## Pending updates
None.

---

## Ground rules (read first)
1. **Ask before you edit.** Before any change to content, structure, style or tooling, ask the clarifying questions you need, batched with AskUserQuestion, recommended option first, trade-offs explained: scope, which chapters and figures change, new visuals, the version bump, drift you found.
2. **The source is the truth; document it as it is.** Describe what the system *does*, not what it should do. Every bug, surprise, dead file or disagreement with another document gets a row in the register (`chapters/B-issues.tex`, `\issuelabel{PREFIX-NN}`) and an `\issue{PREFIX-NN}` tag where the text mentions it. Never fix the documented code as part of documentation work unless asked.
3. **Never invent numbers.** Every count comes from a command named in the caption or in *System anchors* below; example values are labelled "illustrative"; what the code only implies goes in an `inferbox`.
4. **Version every change:** bump `\docversion`/`\docdate` in `meta.tex`, add a row to `chapters/C-history.tex`, update the *Verification baseline* table (`chapters/00-frontmatter.tex`) when you re-verify a source, and update this file.
5. **Build gate + visual check** after every change (see *Build and verification*).
6. **Secrets:** environment variable *names* only, never values.
7. **Git:** commit or push only when asked.
8. **Keep this file current** (files, chapter map, anchors, status, known issues) in the same session.

---

## Files
| Path | Role |
|---|---|
@@FILES_MD@@| `style/` | gldoc house style (copied): `gldoc-palette.tex` (colour tokens), `gldoc-core.tex` (macros, callouts, pills, tables, TikZ, sequence/ER/wireframe kits), `gldoc-doc.tex` (report layer), `gldoc-slides.tex` (Beamer layer) |
| `tools/build.sh` | TeX Live full gate → `check_tex.py` → optional `tools/generate.sh` → latexmk per target (aux in `build/`) → copy PDFs → report pages, undefined refs, overfull boxes. Fails on any error, undefined ref or overfull hbox over 8pt |
| `tools/check_tex.py` | Lint: non-ASCII/`#`/backslash inside `\code`/`\env`/`\ixc`, unknown icons, duplicate labels, `\issue` without a register row, pills in headings |
| `tools/check_texlive.sh` | The TeX Live full gate (from the gldoc skill) |
| `build/` | latexmk output, git-ignored, safe to delete |

---

## Chapter map (source → chapters): the sync contract
When a source changes behaviour, update the chapters listed for it.

| Source / topic | Chapters (file → label) | Key figures and tables |
|---|---|---|
| Overview | `01-overview` → `ch:overview` | `fig:pieces`, `tab:pieces` |
| Appendices | `A-glossary` `app:glossary`, `B-issues` `app:issues`, `C-history` `app:history` | `tab:glossary`, `tab:issues`, `tab:history` |

---

## Build and verification
- **Build:** `tools/build.sh` (or `tools/build.sh <target>`). It must end `exit=0`: 0 undefined refs, nothing over 8pt.
- **Visual check** (into the session scratchpad, never into this folder): `pdftoppm -png -r 75 -f <first> -l <last> <file>.pdf <scratch>/p && montage <scratch>/p-*.png -tile 5x2 -geometry +4+4 <scratch>/m.png`, then open the image; zoom (`-r 110`) on dense figures. Look for overlapping labels, text outside boxes, figures shrunk below ~75 %, tables past the margin.
- **Fidelity:** `pdftotext <file>.pdf - | grep -c "<term>"`; spot-check names and paths against the source.

---

## System anchors (the numbers the document quotes, and the commands that produce them)
| Fact | Value | Command |
|---|---|---|

## Delivery status
| Phase | Content | Status |
|---|---|---|
| 0 | Scaffold (gldoc @@GLDOC_VERSION@@) | **Done** (v0.1, @@ISODATE@@) |

## Known issues and notes (about this document)
- None yet.
