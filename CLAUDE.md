# gldoc (maintainer notes)

A public, stand-alone **Claude Code skill and plugin** for visual-first LaTeX documentation: a pdflatex technical document (report class) and a Beamer deck (metropolis) sharing one design system. `skills/gldoc/SKILL.md` is the skill; `README.md` is the public landing page; this file is for maintaining the repo.

- **Repo:** `github.com/Ziad-Maged/gldoc-skill`, branch `master`. Intended to be public and published as a plugin.
- **Must stay generic:** no references to any particular product, company or private project in any file (style comments, examples, references, templates). Example data is fictional (`app.example.com`, `sara`, `ABCD-xxxx`).
- **Palette:** `panel` (light dashboard theme, indigo/violet, near-black sidebar) is the default; `neutral` is the alternative. Tokens live in their own files (`assets/style/palettes/`).
- **Gate:** refuses to run without a **full TeX Live** (`texlive-full` / `scheme-full` / `texlive-scheme-full`) plus a sanity check (engines, TeX Live ≥ 2023, every package the style loads). No override, by decision (2026-12-17). **Future work:** an opt-in `--allow-partial` override, then possibly a packages-only check.
- **Status (2026-12-17): v1.0.0**, pushed to `master` (`ca1fec7`); not yet published as a plugin.

---

## Ground rules (for work on the skill itself)
1. **Ask before changing** the style, the templates or the rules: batched AskUserQuestion, recommended option first, trade-offs stated.
2. **Test every change** by scaffolding into a scratch folder and building (see *Testing*). Never scaffold inside this repo.
3. **Version:** bump `skills/gldoc/VERSION`, the `version` in `.claude-plugin/plugin.json` and `marketplace.json` together (semver), and add an entry to `CHANGELOG.md`. Projects record the gldoc version they were scaffolded with.
4. **Keep `README.md`, `SKILL.md` and this file in step** with any change to options, files or requirements. `SKILL.md` stays under ~500 lines; details go in `references/`.
5. **Git:** commit or push only when asked.

## Layout
| Path | Role |
|---|---|
| `.claude-plugin/plugin.json`, `marketplace.json` | Plugin manifest and a single-plugin marketplace (`source: "./"`); install: `/plugin marketplace add Ziad-Maged/gldoc-skill`, `/plugin install gldoc@gldoc` |
| `README.md`, `LICENSE` (MIT), `CHANGELOG.md` | Public files |
| `skills/gldoc/SKILL.md` | The skill: frontmatter (name, description = trigger), gate, rules, new/existing workflows, style essentials, file map |
| `skills/gldoc/VERSION` | gldoc version (read by `new_doc.py`) |
| `skills/gldoc/scripts/check_texlive.sh` | The gate. Exit 0/1; `--quiet`. Notes (not failures) when `pdftoppm`/`pdfinfo`/`pdftotext`/`montage` are missing |
| `skills/gldoc/scripts/new_doc.py` | Scaffolder: gate (quiet) → refuse non-empty dir → copy style + templates (fill `@@PLACEHOLDERS@@`, fails on any left) → tools → CLAUDE.md → `.gitignore` → first build |
| `skills/gldoc/assets/style/gldoc-core.tex` | Class-neutral design system (both layers). Needs xcolor + palette first |
| `skills/gldoc/assets/style/gldoc-doc.tex` | Report layer: xcolor, palette, core, geometry, headings, `\part`, headers, enumitem lists, `wflegend`, index, hyperref, `apiroute`, TOC widths. Reads `\doctitle \docshorttitle \docsubject \docauthor` |
| `skills/gldoc/assets/style/gldoc-slides.tex` | Beamer layer: defines `\gldocpostbreak` (uncoloured) **before** the core, metropolis colours, `\gldocfig` |
| `skills/gldoc/assets/style/palettes/{panel,neutral}.tex` | 33 colour tokens each |
| `skills/gldoc/assets/template-doc/` | `main.tex` (copied as `<main>.tex`), `meta.tex`, `preamble.tex`, `chapters/00-frontmatter`, `01-overview`, `A-glossary`, `B-issues`, `C-history` |
| `skills/gldoc/assets/template-slides/slides.tex` | Deck template |
| `skills/gldoc/assets/tools/build.sh`, `check_tex.py` | Project build (`@@TARGETS@@`) and lint, copied into each project |
| `skills/gldoc/assets/sampler/Z-sampler.tex` | Every macro rendered (`--sampler`); doubles as the compile test of the style |
| `skills/gldoc/assets/CLAUDE.template.md`, `gitignore` | Per-project CLAUDE.md and .gitignore |
| `skills/gldoc/references/` | `workflow.md` (rules in depth), `style-reference.md` (every macro; §15 how to write a project add-on), `figures.md`, `pitfalls.md` |

## Testing
```bash
S=<scratch folder>; K=skills/gldoc
python3 $K/scripts/new_doc.py $S/t1 --title "Payments Service & Webhooks" --short Payments --kind both --sampler
python3 $K/scripts/new_doc.py $S/t2 --title "Quarterly Review" --kind slides --palette neutral
python3 $K/scripts/new_doc.py $S/t3 --title "Inventory API" --baseline "inventory-api|main|abc1234|2026-12-01"
```
Each must end `build: exit=0`. Then `pdftoppm` + `montage` the PDFs into the scratch folder and look (title page, sampler pages, slides). Gate failure path: `env -i PATH=/nonexistent /bin/bash $K/scripts/check_texlive.sh` must exit 1 with the install hints. Before a release, also check that no file names a private product: `grep -rniE '<names>' .`.

Last run (2026-12-17, v1.0.0): t1 documentation 16 pages + slides 8, t2 slides 8, t3 documentation 12; all exit 0, 0 undefined refs, 0 overfull boxes; gate failure path OK.

## Known issues and notes
- `tlmgr`/`rpm` detection paths in the gate follow the tools' documented behaviour but were only exercised on Debian (`texlive-full` 2025).
- The plugin manifests have not been tested with `/plugin marketplace add` yet.
- No eval set (`evals/`) yet; the skill description has not been run through a trigger optimiser.
- No CI: a full TeX Live image is several GB.
