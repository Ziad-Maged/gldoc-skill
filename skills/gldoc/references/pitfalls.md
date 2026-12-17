# pdflatex, TikZ and Beamer pitfalls

Every item here was hit while building real documents with this style or the gldoc skill itself. When a build fails or a page looks wrong, check this list first.

## Contents
- Inline macros
- TikZ
- Tables
- Floats and layout
- Beamer
- Build and lint

## Inline macros
- **`\code` and `\env` are url-based.** Inside them: no non-ASCII, no `#`, no `%`, no macros (`\dots`, `\\`, `\textbackslash` print literally). Write `...`; drop the `#`; for code with backslashes use `{\ttfamily ...}` or `\lstinline[style=base]!...!`. `tools/check_tex.py` catches most of these.
- **`\code{...&...}` inside a TikZ node** breaks (alignment tab). Split the text.
- **No pills, `\issue` or TikZ in `\part`/`\chapter`/`\section` titles** (TOC and bookmarks break). The lint catches it.
- **`\ref` to an unnumbered section prints nothing.** Use `page~\pageref{...}` (e.g. `sec:baseline`).
- **Pills inside TikZ nodes** are tall and push text around; write the word as plain text in figures.
- **Unicode in body text:** pdflatex needs a `\newunicodechar` for symbols such as `→ ≤ ≥ ≈ ×`; the core defines the common ones. In TikZ, `\textleftrightarrow` doesn't exist in T1: use `$\leftrightarrow$`.
- **Icons:** fontawesome5 has no `\faXxxAlt` for "-alt" icons; add `\providecommand{\faXxxAlt}{\faIcon{xxx-alt}}` (core has the common ones). The lint lists unknown icons.

## TikZ
- **`\foreach` items containing `,` or `/` must be braced:** `{Scan, newest first}`, `{cli/registry.ts}`. A stray split shows as `Undefined color 'Did it work'` or `Unknown function`. Most common error.
- **Underscores in `\foreach` lists** that end up as text must be written `\_` (you can't wrap a loop variable in `\code`).
- **No `\ifnum…\fi` inside option lists.** Compute first: `\ifnum\i=1 \def\c{Accent}\else\def\c{InkFaint}\fi`, then `text=\c`. Avoid `\b` and `\e` as loop variables.
- **Node names can't contain decimals.** Name with `[count=\i]`, not with `\y` values.
- **Don't name a style `out`, `in`, `step`** or any other existing key. Don't name a node `p` in a figure that draws edges to it (an edge went to the wrong place).
- **Style order:** `box`-based styles reset font, `align` and colours. A custom style must not include `box`: write `[box,warnb,mine]` with `mine` last, or the colour silently disappears.
- **Wireframe fonts go in `font=`** (`font=\wft\bfseries`), never as a bare option. `\wfbadge`, `\wfchip`, `\wfbtn` draw nodes: call them at picture level, never inside `\node{…}`.
- **Paragraph settings in a node** (`\hyphenpenalty`, `\raggedright` tweaks) only apply if the node text ends with an explicit `\par`: TikZ ends the paragraph after closing its group. A setting in `font=` that is an assignment (`\hyphenpenalty=…`) fails with "Missing number".
- **If a label wraps or overlaps**, widen `text width` or the spacing; don't go below `\scriptsize` (wireframes excepted).
- **pgfplots `yticklabels` with `ytick=data`** follow the order of the coordinates, not of `symbolic y coords`.

## Tables
- `\begin{tabular}` can't take a `Y` column: use `tabularx{\linewidth}` or `xltabular`. A `\caption` needs `xltabular` (not `tabularx` inside `center`).
- LaTeX's `\input` inside an `xltabular` body breaks the alignment: use `\rawinput{file}` for generated rows; plain `\input` for generated TikZ.
- `\grp{n}{…}` already ends the row; don't add `\\`.
- Wide pills in narrow columns overflow; widen the column or use the short pill text.

## Floats and layout
- **Mixing `[H]` and `[htbp]` in one chapter** lets a deferred float land on a page that already holds an `[H]` figure, which overflows it. In chapters full of wireframes, make every figure `[H]`.
- A section that holds only a float can leave its heading behind at the bottom of a page: pin that figure with `[H]`.
- **TOC widths:** the report defaults overlap "19.20" with its title; `gldoc-doc.tex` widens them. Widen again for three-digit figure numbers or a deeper `tocdepth`.
- Title-page text is positioned absolutely: keep long titles to three lines at 34pt (the scaffold chains title, subtitle, badge and version so a long title pushes the rest down).

## Beamer
- Pass xcolor options through the class: `\documentclass[…,xcolor={table,dvipsnames}]{beamer}`. Loading xcolor again with options clashes.
- **Colour inside listings' `postbreak` breaks Beamer** ("Missing number, treated as zero … \kern" at the first code line): Beamer's `\color` is overlay-aware. `gldoc-slides.tex` therefore defines `\gldocpostbreak` without colour *before* loading the core. Don't add colour there.
- A frame with `codebox`, `\lstinline` or tricky `\code` needs `[fragile]`.
- No enumitem in Beamer: `checks`/`ticks`/`crosses`/`wflegend` are document-only. No `xltabular`, `apiroute`, `\part`, index.
- Scale figures with `\gldocfig` (adjustbox), never `\resizebox`.

## Build and lint
- Run from the project root (`tools/build.sh`); aux files go to `build/`, `\include`d chapters need `build/chapters/` (the build creates it).
- The build fails on undefined references and on overfull boxes over 8pt; a few under 2pt are tolerated. Find an overfull box by the line range in `build/<job>.log`.
- `\includeonly` partial builds show `??` for references to excluded chapters: expected.
- **Generated files** (tables or figures computed from code) live in `generated/` and are produced by `tools/generate.sh`, which the build runs; never edit them by hand.
