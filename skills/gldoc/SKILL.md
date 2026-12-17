---
name: gldoc
description: Write technical documentation and slide decks in LaTeX using gldoc, a visual-first pdflatex report and Beamer deck with a semantic colour palette, callouts, pills, TikZ architecture/sequence/state/ER diagrams, wireframes, a known-issues register and a gated build. Use this skill whenever the user asks for a PDF or LaTeX documentation set, a developer reference, a design document, an architecture write-up, a technical guide or a presentation "with gldoc" or in a polished LaTeX style, wants to scaffold a new LaTeX doc project, or wants to edit or rebuild a document made with gldoc, even if they don't name the skill. Requires a full TeX Live installation; the skill refuses to run without it.
---

# gldoc: visual-first LaTeX documentation

gldoc turns a subject (usually a codebase) into a **visual-first technical document** (pdflatex, report class) and/or a **slide deck** (Beamer + metropolis) that share one design system: semantic colour tokens, Inter + Source Code Pro, glance boxes, callouts, pills, TikZ diagram kits, wireframes, long tables, an issues register, a revision history and a strict build.

The skill folder (the directory holding this file) is referred to below as `<skill>`.

## Step 0: the TeX Live gate (always first)
```bash
bash <skill>/scripts/check_texlive.sh
```
If it exits non-zero, **stop**: do not scaffold, write `.tex` files, or try to work around it with a partial install, another engine or an online compiler. Show the user the script's message (what is missing and the install command) and wait. gldoc only works on a full TeX Live (`texlive-full` on Debian/Ubuntu, `scheme-full` via tlmgr/MacTeX, `texlive-scheme-full` on Fedora). Every project's `tools/build.sh` runs the same gate.

## The four working rules
These come from long-lived documentation projects. `references/workflow.md` explains each in depth; read it on the first gldoc job of a session.

1. **Ask first.** Before writing or changing anything, ask clarifying questions with AskUserQuestion, batched (≤ 4 per call), recommended option first with honest trade-offs: audience, output (doc/slides/both), scope, outline, visuals, palette, location, phasing, which numbers will be quoted. Skip what the conversation already settled.
2. **The source is the truth.** Read the code before describing it; describe what it *does*. Never invent numbers: every count comes from a command you name. Implied-but-unproven claims go in an `inferbox`; bugs, surprises and drift get a `PREFIX-NN` row in the known-issues register plus an `\issue{}` tag in the text. Secrets: names only.
3. **Version every change.** Bump `\docversion`/`\docdate` in `meta.tex`, add a revision-history row, update the verification baseline when re-verifying, and keep the project's `CLAUDE.md` current (files, chapter map, anchors, status).
4. **Build gate + visual check.** `tools/build.sh` must end `exit=0` (no error, 0 undefined refs, no overfull box > 8pt). Then render the changed pages into the session scratchpad and look at them, zooming on every new figure.

## New document
1. Gate (step 0), then ask (rule 1). Propose an outline: parts → chapters, and the figure each concept gets.
2. Scaffold and build once:
   ```bash
   python3 <skill>/scripts/new_doc.py <project-dir> --title "…" --short "…" \
     --subtitle "…" --author "…" --audience "…" \
     --kind doc|slides|both  --palette panel|neutral  [--sampler] \
     [--main documentation] [--baseline "Repo|branch|commit|date"]...
   ```
   It refuses a non-empty folder, copies the style into `<project>/style/`, writes the main file, `meta.tex`, `preamble.tex`, chapter and appendix stubs (glossary, known-issues register, revision history), `slides.tex`, `tools/` (build, lint, gate), a `.gitignore` and a filled-in `CLAUDE.md`, then runs the build. `--sampler` adds an appendix that renders every macro (a catalogue to copy from; remove its `\include` before shipping). Vocabulary specific to one system (component pills, roles, page shells) goes in a project add-on file (`references/style-reference.md` §15).
3. Write the chapters (one file each in `chapters/`, `\include`d from the main file, grouped under `\part[subtitle]{Title}`). Every chapter:
   - opens with a `glance` box (2–5 facts);
   - gives each concept a figure (see `references/figures.md` for which visual fits which concept, with recipes);
   - uses `xltabular` tables in the standard pattern for repeated facts;
   - ends sections with a `filebox` naming the files behind them;
   - tags known issues with `\issue{ID}` and adds the register rows.
4. Fill the front matter: the title-page constellation (one icon per component), the *Visual language* table (add the project's own pills), the verification baseline.
5. Build, visual check, fix, repeat. Then version (rule 3) and update `CLAUDE.md`.
6. Report to the user: page count, the build line, what was verified against which commits, the register rows added, anything left `\TOCONFIRM`.

For slides, follow the same rules: one idea per frame, figure first, `\gldocfig{0.7\textheight}{…}` for pictures, `[fragile]` on frames with code. When a deck accompanies a document, reuse the document's TikZ code and numbers.

## Existing document
Gate → read the project's `CLAUDE.md` (its rules and chapter map override this file) → check the sources against the verification baseline → ask → edit → build → visual check → version. The project's `style/` is a copy: fix style bugs in `<skill>/assets/style/` and copy them back. Documents not scaffolded by gldoc (no `style/gldoc-*.tex`) follow their own rules.

## Style essentials (details in `references/style-reference.md`)
- **Colours:** only the semantic tokens (`Accent`, `AccentTwo`, `Ink`/`InkSoft`/`InkFaint`, `Surface`/`Sunken`/`Canvas`, `Line`/`LineStrong`, `Sidebar*`, and `Danger`/`Warning`/`Success`/`Info` each with `Soft`/`Ink`/`Border`). Never hex in content. Give each recurring component a `\colorlet` + pill in `preamble.tex` and use that colour in every figure.
- **Inline:** `\code{}` (ASCII only, no `#`, no macros), `\env{NAME}`, `\term{}`, `\proj{}`, `\fileref{path}{lines}`, `\issue{ID}`.
- **Pills:** `\LOW…\CRITICAL`, `\NOTSTARTED \INPROGRESS \DONE \TOCONFIRM`, `\mGET…\mDELETE`, `\yes \no \todo`, `\pill{bg}{fg}{text}`; never in headings.
- **Callouts:** `glance`, `rulebox`, `secbox`, `notebox`, `goodbox`, `issuebox`, `tipbox`, `inferbox`, `filebox`, `callout{Family}{title}`.
- **TikZ:** node styles `box svc svctwo dark ok warnb bad infob muted store decision cluster icon num`; arrows `flow aflow bflow gflow rflow wflow async`; labels `lbl`; kits `\seqhead…`, `state…`, `\erent`, the `\wf…` wireframe macros.
- Figures: `figure` → `\centering` → `adjustbox{max width=\linewidth}` → `tikzpicture` → `\caption` → `\label`.

Before debugging a failed build or a broken layout, read `references/pitfalls.md`: most failures (braces in `\foreach`, style order, `\code` contents, `[H]` vs `[htbp]`, Beamer colour in listings) are already documented there.

## Files in this skill
| Path | What it is |
|---|---|
| `scripts/check_texlive.sh` | The TeX Live full gate (`--quiet` for no output on success) |
| `scripts/new_doc.py` | Scaffolder (`--help` for options) |
| `assets/style/` | `gldoc-core.tex`, `gldoc-doc.tex`, `gldoc-slides.tex`, `palettes/{panel,neutral}.tex` (`panel` is the default) |
| `assets/template-doc/`, `assets/template-slides/` | Project templates (`@@PLACEHOLDERS@@` filled by the scaffolder) |
| `assets/tools/` | `build.sh` and `check_tex.py`, copied into each project |
| `assets/sampler/Z-sampler.tex` | Every macro rendered: copy blocks from it |
| `assets/CLAUDE.template.md` | The per-project CLAUDE.md |
| `references/workflow.md` | The four rules in depth, the question checklist, editing existing docs |
| `references/style-reference.md` | Every macro, environment, style and token, with signatures |
| `references/figures.md` | Which visual for which concept, figure/wireframe/sequence recipes, the visual-check commands |
| `references/pitfalls.md` | Known pdflatex/TikZ/Beamer traps and their fixes |
