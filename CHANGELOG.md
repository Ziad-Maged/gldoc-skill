# Changelog

All notable changes to gldoc. Versions follow [Semantic Versioning](https://semver.org/); the version lives in `skills/gldoc/VERSION` and `.claude-plugin/plugin.json` / `marketplace.json`.

## 1.0.0 (2026-12-17)
First version.
- Style: a class-neutral core, a report layer (pdflatex) and a Beamer layer (metropolis), with two palettes: `panel` (default) and `neutral`.
- Scaffolder `new_doc.py`: document, slides or both, verification baseline rows, optional style sampler, first build.
- Per-project tools: `build.sh` (gate, lint, latexmk, report; fails on errors, undefined references and overfull boxes over 8pt) and `check_tex.py` (lint).
- Gate `check_texlive.sh`: refuses to run without a full TeX Live.
- References: working rules, every macro, figure recipes, pitfalls.
- Packaged as a Claude Code plugin with a single-plugin marketplace.
