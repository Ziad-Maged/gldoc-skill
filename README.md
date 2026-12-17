# gldoc

**Visual-first technical documentation and slide decks in LaTeX, as a Claude Code skill.**

gldoc turns a subject (usually a codebase) into a polished PDF: a **technical document** (pdflatex, report class) and/or a **slide deck** (Beamer + metropolis) that share one design system. Claude scaffolds the project, reads your sources, writes the chapters with a figure for every concept, and only hands it back once the build is clean.

## What you get
- **One design system** for documents and decks: semantic colour tokens (two palettes, `panel` by default and `neutral`; rebrand by editing hex values in one file), Inter + Source Code Pro.
- **Callouts and pills:** at-a-glance boxes, rules, security notes, tips, "inferred from code" boxes, file boxes; severity, status and HTTP-method pills.
- **TikZ kits:** architecture diagrams (node and arrow styles), sequence diagrams, state machines, ER diagrams, pgfplots charts and UI **wireframes** (browser frame, sidebar, chips, buttons, tables, numbered callouts).
- **Front matter and appendices:** a title page, a reading guide, a verification baseline (which commit each chapter was checked against), a glossary, a **known-issues register** with clickable issue tags, and a revision history.
- **A gated build:** `tools/build.sh` lints the sources, builds with latexmk and fails on any error, undefined reference or overfull box over 8pt.
- **Working rules for Claude:** ask before writing, describe what the code *does* (never invent numbers), version every change, and check every page visually.

## Requirements
- **A full TeX Live** (TeX Live 2023 or newer): `texlive-full` on Debian/Ubuntu, `scheme-full` via `tlmgr` or MacTeX, `texlive-scheme-full` on Fedora. The skill checks this first and **refuses to run** on a partial install.
- Python 3 and bash.
- Optional, for the visual check: `pdftoppm`, `pdfinfo`, `pdftotext` (poppler-utils) and `montage` (ImageMagick).

Check your machine with:
```bash
bash skills/gldoc/scripts/check_texlive.sh
```

## Install
**As a plugin** (in Claude Code):
```text
/plugin marketplace add Ziad-Maged/gldoc-skill
/plugin install gldoc@gldoc
```

**As a plain skill:** copy or symlink the skill folder into your skills directory.
```bash
git clone https://github.com/Ziad-Maged/gldoc-skill.git
ln -s "$PWD/gldoc-skill/skills/gldoc" ~/.claude/skills/gldoc       # every project
# or: ln -s "$PWD/gldoc-skill/skills/gldoc" <project>/.claude/skills/gldoc
```

## Use
Ask Claude for documentation, for example:
- "Write developer documentation for this repo with gldoc."
- "Make a slide deck explaining our payment flow, in the gldoc style."
- "Re-verify chapter 3 of the docs against the latest commit and rebuild."

Claude asks a few batched questions (audience, scope, outline, visuals, palette), then scaffolds and builds. You can also scaffold by hand:
```bash
python3 skills/gldoc/scripts/new_doc.py ./my-docs --title "Payments Service" \
  --kind both --palette panel --sampler
cd my-docs && tools/build.sh
```
`--sampler` adds an appendix that renders every macro, a catalogue to copy from (remove it before shipping). Run `new_doc.py --help` for every option.

A scaffolded project looks like this:
```text
my-docs/
├── documentation.tex   meta.tex   preamble.tex   slides.tex
├── chapters/           00-frontmatter, 01-overview, A-glossary, B-issues, C-history
├── style/              gldoc-palette, gldoc-core, gldoc-doc, gldoc-slides (a copy)
├── tools/              build.sh, check_tex.py, check_texlive.sh
└── CLAUDE.md           the project's own rules, chapter map and status
```

## Repository layout
| Path | What it is |
|---|---|
| `skills/gldoc/SKILL.md` | The skill Claude loads |
| `skills/gldoc/scripts/` | `check_texlive.sh` (the gate), `new_doc.py` (the scaffolder) |
| `skills/gldoc/assets/` | Style files and palettes, document and slide templates, project tools, the style sampler |
| `skills/gldoc/references/` | Working rules, the macro reference, figure recipes, pitfalls |
| `.claude-plugin/` | Plugin and marketplace manifests |

## Roadmap
- An opt-in override of the full TeX Live requirement that checks only the packages the style loads.
- Tested gate detection on MacTeX, TUG installs and Fedora.

## License
[MIT](LICENSE)
