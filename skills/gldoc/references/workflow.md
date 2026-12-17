# The gldoc working rules, in detail

Four rules govern every gldoc job. They come from long-lived documentation projects, where each one fixed a recurring failure. The reasons matter: knowing them lets you apply the rules to situations they don't name.

## Contents
1. Ask first
2. The source is the truth (and the known-issues register)
3. Versioning and the project's CLAUDE.md
4. Build gate and visual check
5. Editing an existing gldoc document

---

## 1. Ask first
**Why:** documentation is long and expensive to redo; a wrong audience, scope or outline wastes days. A few batched questions up front are far cheaper.

Before writing or changing anything, batch questions with AskUserQuestion (up to 4 per call, several calls if needed). Put the recommended option first, labelled "(Recommended)", and state the trade-off of each option honestly. Make each question self-contained (the user may only see the dialog). Expect "Other" answers that change the plan, and follow up on new ambiguities.

Topics to cover for a **new** document:
- **Audience** (developers, operators, stakeholders, end users) and therefore depth and tone.
- **Output:** document, slides or both; one PDF or several.
- **Scope:** which systems, repos, branches; what is out of scope.
- **Structure:** parts and chapters (propose an outline); front matter; which appendices (glossary, issues register, history are standard).
- **Visuals:** which figure types matter most (see `figures.md`); wireframes or not; real labels from the code.
- **Palette:** `panel` (default) or `neutral`, or a brand palette; a project add-on (pills, roles, page shells) or not.
- **Location:** where the project folder goes; is it its own git repo; who commits (never you unless asked).
- **Phasing:** deliver in phases with review stops, or all at once.
- **Numbers:** which counts the document will quote and which command produces each.

For a **change** to an existing document: scope, which chapters and figures change, whether a new visual is wanted, the version bump, and any drift you found between the document and the source.

When the conversation already answered a question, don't ask it again; state the assumption instead.

## 2. The source is the truth
**Why:** a document that describes intended behaviour instead of actual behaviour sends readers into bugs. These documents are trusted because they never hide drift.

- Read the code (or the source material) before writing about it. Describe what it **does**, not what it should do, even when it is obviously a bug.
- **Never invent numbers.** Every count (routes, models, lines, commands, keys) comes from a command you ran; name the command in the caption or in the project's CLAUDE.md *System anchors* table. Example values are labelled "illustrative".
- Anything the code implies but doesn't prove (hosting, intent, production settings) goes in an `inferbox`. A claim that needs a running system or a decision gets `\TOCONFIRM` and a reproduction idea.
- **Known-issues register** (`chapters/B-issues.tex`, Appendix B in the scaffold):
  - One row per bug, surprise, dead file, or disagreement with another document (README, CLAUDE.md, comments): `\issuelabel{PREFIX-NN} & where & \LOW..\CRITICAL & issue and impact & see\\`.
  - Prefixes: one per component (`SRV`, `WEB`, `API`…) and `DOC` for documentation drift. Group rows with `\grp`.
  - Where the text mentions the issue, tag it `\issue{PREFIX-NN}` (a clickable pill); an `issuebox` for the important ones.
  - IDs are stable. A fixed issue keeps its row, marked `\DONE`, until the next major version.
  - Never fix the documented code or other projects' docs as part of documentation work unless the user asks; log it instead.
- **Verification baseline** (front matter, `sec:baseline`): the branch and commit of every source the document was checked against. Get them with `git -C <repo> log -1 --format='%h %cs'` and `git -C <repo> branch --show-current`.
- Secrets: environment variable **names** only, never values, including dev credentials in compose files.

## 3. Versioning and the project's CLAUDE.md
**Why:** the documents are maintained for months; without a version trail nobody knows what was verified when.

On **every** change:
1. Bump `\docversion` and `\docdate` in `meta.tex` (patch for corrections, minor for new sections or a re-verification, major for a restructure).
2. Add a row to `chapters/C-history.tex`: version, date, a summary that names what changed and why, chapters touched.
3. Update the *Verification baseline* table if you re-verified a source.
4. Update the project's `CLAUDE.md`: status line, *Files*, *Chapter map* (source → chapters → figure/table labels), *System anchors* (every quoted number and its command), *Delivery status*, *Known issues and notes*. Delete what has gone stale.
5. If the project sits inside a larger repository or workspace whose CLAUDE.md lists documentation folders, update that entry too.

The CLAUDE.md written by the scaffold has these sections ready. Keep it accurate: it is how the next session (or person) picks the work up.

## 4. Build gate and visual check
**Why:** LaTeX failures are often silent (a missing reference prints `??`, an overfull box clips text), and TikZ layouts can't be judged from source.

- `tools/build.sh` must end `build: exit=0`: no LaTeX error, 0 undefined references, no overfull hbox over 8pt. It runs the TeX Live gate and `check_tex.py` first. Fix problems; don't relax the checks.
- Then the visual check (commands in `figures.md`): render the changed pages into the session scratchpad, look at a contact sheet, zoom on every new figure. Fix overlaps and rebuild.
- Fidelity spot-check: `pdftotext doc.pdf - | grep -c "<term>"` for names and paths you introduced.
- Report results faithfully to the user: page counts, the build line, anything you could not check (e.g. no `montage` installed).

## 5. Editing an existing gldoc document
1. Run `scripts/check_texlive.sh` (the gate). Stop if it fails.
2. Read the project's `CLAUDE.md` first: its ground rules, chapter map and anchors override the generic guidance here.
3. Check the sources against the *Verification baseline*; if they moved, re-read the code a chapter covers before editing it, and log drift.
4. Ask (rule 1), edit, build, visual check, version (rule 3).
5. The project's `style/` is a copy. If the style itself needs a fix, make it in the skill (`assets/style/`) and copy it back to the projects that use it, noting the gldoc version in their CLAUDE.md.

Documents not scaffolded by gldoc (their own preamble, no `style/gldoc-*.tex`) are not gldoc documents: follow their own CLAUDE.md or README, and only port gldoc pieces into them when asked.
