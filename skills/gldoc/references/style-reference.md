# gldoc style reference

Every macro, environment and style the gldoc files define. Signatures are exact. Read this before writing or editing content; the sampler (`assets/sampler/Z-sampler.tex`) shows each one rendered.

## Contents
1. Files and load order
2. Colour tokens
3. Fonts and page
4. Inline macros
5. Pills
6. Callouts
7. Lists
8. Tables
9. Code
10. Structure (parts, chapters, cards, index)
11. TikZ node and arrow styles
12. Diagram kits (sequence, state, ER)
13. Wireframe kit
14. Slides-only helpers
15. Writing your own add-on

---

## 1. Files and load order
| File | Loaded by | Holds |
|---|---|---|
| `style/gldoc-palette.tex` | `gldoc-doc` / `gldoc-slides` | The 33 colour tokens (a copy of `palettes/panel.tex` or `neutral.tex`) |
| `style/gldoc-core.tex` | both layers | Fonts, packages, derived colours, inline macros, pills, callouts, `\issue`, `\phasecard`, listings + `codebox`, table macros, TikZ styles, sequence/ER/wireframe kits |
| `style/gldoc-doc.tex` | `preamble.tex` | xcolor, palette, core, then geometry, headings, `\part` pages, headers, enumitem lists, `wflegend`, captions, index, hyperref, `apiroute`, TOC widths |
| `style/gldoc-slides.tex` | `slides.tex` | palette, core, metropolis theme coloured with the tokens, `\gldocfig` |
| `style/<name>.tex` | optional, after a layer | Your own add-on: project pills, roles, page shells (see §15) |

Document: `main.tex` → `\input{preamble}` → `\input{meta}` + `\input{style/gldoc-doc}` + add-ons + project macros.
Slides: `\documentclass[11pt,aspectratio=169,xcolor={table,dvipsnames}]{beamer}` → `\input{meta}` → `\input{style/gldoc-slides}` + add-ons.
Both need `\PassOptionsToPackage{obeyspaces,spaces}{url}` before `\documentclass`.

## 2. Colour tokens
Use only these names in figures and macros, never hex. The palette file is the only place hex values live.

| Group | Tokens |
|---|---|
| Accent | `Accent`, `AccentTwo`, `AccentSoft`, `AccentInk`, `AccentBorder` |
| Ink (text) | `Ink`, `InkSoft`, `InkFaint` |
| Surfaces | `Surface` (white), `Sunken`, `Canvas` |
| Lines | `Line`, `LineStrong` |
| Dark sidebar | `Sidebar`, `SidebarRaised`, `SidebarLine`, `SidebarInk` |
| States (each with `Soft`, `Ink`, `Border`) | `Danger`, `Warning`, `Success`, `Info` |
| Derived (core) | `CodeInk` (= AccentInk), `AccentTwoSoft`, `AccentTwoInk`, `AccentTwoBorder`, `SidebarSoft`, `SidebarInkDark` |

A **colour family** is a name with `Soft`/`Ink` variants: `Accent`, `AccentTwo`, `Danger`, `Warning`, `Success`, `Info`. `callout`, `\seqnote` and `\wfbadge` take a family.

Palettes shipped: `panel` (light dashboard theme: indigo/violet, near-black sidebar; default) and `neutral` (steel blue/teal/slate). To rebrand a project, edit the hex values in its `style/gldoc-palette.tex`, or add a new palette file to the skill.

To mark the components of a system, define one colour per component in the project preamble and reuse it everywhere: `\colorlet{ProjApi}{AccentTwo}` + `\newcommand{\pAPI}{\pill{ProjApi}{white}{API}}`.

## 3. Fonts and page
- Inter as the sans default (`\usepackage[sfdefault]{inter}`), Source Code Pro at 0.84 for code. Inter is wide: give TikZ nodes a generous `text width`.
- Report: A4, `11pt`, `oneside,openany`, margins 2.6/2.4/2.3/2.3 cm, no paragraph indent, `\parskip` 0.55em, line spread 1.06, `tocdepth` 1, `secnumdepth` 2.
- Headers: chapter mark on the left, `\docshorttitle` on the right, page number centred, all in faint ink.

## 4. Inline macros
| Macro | Use |
|---|---|
| `\code{text}` | Path, identifier, short code. url-based: breaks anywhere, keeps spaces; no non-ASCII, `#`, `%` or macros inside |
| `\env{NAME}` | Environment variable *name* (never a value) |
| `\term{word}` | Highlighted defined term |
| `\proj{Name}` | Project or component name in bold sans |
| `\fileref{path}{lines}` | `path:12-40` |
| `\chref{label}` | "Chapter N" |
| `\dsec{n}` | Faint "§n" |
| `\ix{word}`, `\ixc{path}` | (doc only) print and index; `\ixc` indexes in typewriter |
| `\rawinput{file}` | Expandable `\input` for generated rows inside an `xltabular` body |
| `\issue{ID}` | Clickable red pill that jumps to the register row `\issuelabel{ID}` |

## 5. Pills
`\pill{bg}{fg}{text}`: robust (fine in captions and tables), **not** in headings.

| Family | Macros |
|---|---|
| Levels | `\LOW \MEDIUM \HIGH \CRITICAL` |
| Reversibility | `\REV \PART \IRREV \READ` |
| Log severities | `\sevDebug \sevInfo \sevWarn \sevError \sevCritical` |
| Status | `\NOTSTARTED \INPROGRESS \DONE \TOCONFIRM` |
| HTTP methods | `\mGET \mPOST \mPUT \mPATCH \mDELETE`, or `\method{POST}` |
| Marks | `\yes` (green tick), `\no` (red cross), `\todo` (empty box) |

## 6. Callouts
All are breakable tcolorboxes with a 3pt left rule and an icon title. The optional argument replaces the title.

| Environment | Colour | Use |
|---|---|---|
| `glance` | Accent | **Every chapter opens with one**: 2–5 bullet facts |
| `rulebox[title]` | Info | Rules the reader must follow |
| `secbox[title]` | Danger | Security consequences |
| `notebox[title]` | Warning | Caveats, easy mistakes |
| `goodbox[title]` | Success | Outcome of a phase or a step |
| `issuebox[title]` | Danger | A known issue (title usually `Known issue \issue{ID}`) |
| `tipbox[title]` | Success | Shortcuts |
| `inferbox[title]` | AccentTwo | "Inferred from code": implied, not proven (hosting, intent) |
| `filebox[title]` | Info | "Where it lives": the files behind the section above |
| `callout[tcb opts]{Family}{title}` | any family | Generic form |

## 7. Lists (document only; enumitem)
- `itemize` (accent bullets), `enumerate` (bold accent numbers).
- `checks` (empty boxes: verification steps), `ticks` (green ✓), `crosses` (red ✗).
- `wflegend`: numbered with the same dots as `\wfcallout`, under a wireframe.

## 8. Tables
- Macros: `\hd{Header}` (header cell), `\hrow` (header row colour, put first in the row), `\grp{ncols}{Group title}` (a group row; it ends the row itself), column types `L{w}` (ragged), `Y` (flex, tabularx/xltabular only), `C{w}`.
- Environments `tsmall` (small) and `tfoot` (footnotesize) wrap a table and turn on alternating rows.
- Rules: booktabs `\toprule \midrule \bottomrule`, coloured `LineStrong`.
- **Every multi-page table** uses this exact pattern (a "(continued)" head and one List-of-Tables entry):

```latex
\begin{tsmall}
\begin{xltabular}{\linewidth}{@{}L{3cm}Y@{}}
\caption{What the table lists.}\label{tab:name}\\
\toprule
\hrow \hd{Col A} & \hd{Col B}\\
\midrule\endfirsthead
\multicolumn{2}{@{}l}{\footnotesize\itshape\color{InkSoft}Table \thetable\ (continued)}\\
\toprule
\hrow \hd{Col A} & \hd{Col B}\\
\midrule\endhead
\grp{2}{A group}
cell & cell\\
\bottomrule
\end{xltabular}
\end{tsmall}
```
- Short tables in a `center` with `tabular` (no `Y`) or `tabularx{\linewidth}`.

## 9. Code
- `\begin{codebox}[title]{language} … \end{codebox}`: listing in a sunken box with a tab title. Languages: `plain`, `js`, `jsonc`, plus any listings language (`bash`, `Python`, `SQL`).
- Listings style `base`; Unicode in listings needs a `literate` entry (`→ … • ≤ ≥ ∉ ∈ − × § ≈ ↔ ✅` exist). ASCII only otherwise (listings cannot print Arabic etc.).
- Inline code with backslashes: `\lstinline[style=base]!\foo{x}!`.

## 10. Structure
- `\part[subtitle]{Title}`: full-page dark part page (doc).
- Chapters: number tile + accent rule. Numberless chapters (`\chapter*`) get a rule under the title.
- `\phasecard{n}{title}{projects}{depends on}{outcome}{design refs}{status pill}`: card that opens a delivery-phase chapter.
- `apiroute` (doc): endpoint reference card.
  ```latex
  \begin{apiroute}{POST}{/api/auth/login}{\pill{Sunken}{InkSoft}{public}}
  \begin{epfields}
    \epf{Handler}{\code{authController.login}}
    \epf{Body}{\code{{username, password}}}
  \end{epfields}
  \end{apiroute}
  ```
  Keep the first two arguments literal so a script can diff them against the router files. Field order used so far: Access/Checks, Handler, Services, Input, Success, Errors, Effects, Called by, Client, Notes.
- Index: `\makeindex[intoc,columns=2]` is set; put `\index{term}` right after the `\label` of the defining chapter or section; `\printindex` at the end.

## 11. TikZ node and arrow styles
| Kind | Styles |
|---|---|
| Boxes | `box` (white), `svc` (accent), `svctwo` (AccentTwo), `dark`, `ok`, `warnb`, `bad`, `infob`, `muted` (external/greyed) |
| Others | `store` (database cylinder), `decision` (diamond), `cluster` + `clabel` (dashed group with caption), `icon` / `iconsoft` (round icon), `tag` (small label), `num` / `numb` (numbered step dots), `base` (plain text) |
| Arrows | `flow` (neutral), `aflow` (request, accent), `bflow` (external call, AccentTwo), `gflow` / `rflow` / `wflow` (success/failure/warning paths), `async` (dashed: optional or later) |
| Edge labels | `lbl` (white background), `lblc` (canvas background, inside clusters) |

Order matters: `box`-based styles reset font, alignment and colours. A custom style must not include `box`; write `[box,warnb,mystyle]` with the custom style last.

## 12. Diagram kits
**Sequence** (participants at y=0, time grows downward in negative y):
- `\seqhead{name}{x}{label}{icon}{style}`: a head node; `style` is a box style (`box`, `svc`, `svctwo`, `warnb`).
- `\seqlife{name}{bottom y}`: dashed lifeline.
- `\seqmsg[style]{from}{to}{y}{text}`: message (`msg` default, `ret` dashed return, or any arrow style).
- `\seqself{who}{y}{text}`: self-call loop with text to its right (keep notes clear of it).
- `\seqnote{x}{y}{width}{text}{Family}`: coloured note.
Space heads 6 units apart and messages 0.6–1.1 apart.

**State machine:** `state`, `stateok`, `statebad`, `statewarn`, `statefinal`, `init` (start dot), `trans` arrows with `lbl` labels.

**ER:** `\erent{name}{(x,y)}{Model \textrightarrow\ table}{field\\field}` draws `name-h`, `name-b` and the frame `name`; connect `rel` edges to `name`.

**Charts:** pgfplots with the house axis style already set (sans ticks, `Line` grid). Use `fill=Accent,draw=none` bars; with `ytick=data`, `yticklabels` follow the coordinate order.

**Trees:** `dirtree` with `\DTcomment{…}`.

## 13. Wireframe kit
Draw on a 14-unit-wide canvas (cm), let `adjustbox` scale it. Fonts: `\wft` (text), `\wfts` (small), used as `font=\wft`.

| Macro | Draws |
|---|---|
| `\wfbrowser{w}{h}{url}` | Canvas with a browser bar |
| `\wfwindow{w}{h}` | Plain app window |
| `\wfnav{h}{brand}{active}{g/GROUP,i/Item,…}` | Dark sidebar 3.3 wide from x=0; `g/` group caption, `i/` item; `active` is highlighted |
| `\wfheader{x0}{x1}{top}{title}{subtitle}` | Page header with search, theme and avatar (`\wfavatar`, default JD) |
| `\wfchip{x}{y}{text}`, `\wfchipon{…}` | Filter chips (west-anchored) |
| `\wfbtn{x}{y}{text}`, `\wfbtnghost`, `\wfbtndanger` | Buttons, **east**-anchored at x |
| `\wfbadge{x}{y}{Family}{text}` | Small status badge |
| `\wfcard{x0}{y0}{x1}{y1}` | White card |
| `\wfbox{x0}{y0}{x1}{y1}{label}` | Grey placeholder (image, chart) |
| `\wfline{x}{y}{length}` | Grey text-line placeholder |
| `\wfinput{x}{y}{w}{placeholder}` | Form field |
| `\wfthead{x0}{x1}{y}{x/Label,…}` | Table header row (rows drawn by hand) |
| `\wfcallout{n}{x}{y}` | Numbered dot on the picture |
| `\wfnum{n}` | The same dot in text |
| `\wfpage{client}{path}` | After `\caption`: label `wf:client:path`, for route-coverage scripts |

These draw nodes themselves: call them at picture level, never inside `\node{…}`.

## 14. Slides-only helpers
- `\gldocfig{max height}{tikz}`: centred, scaled to the frame (`0.7\textheight` typical).
- metropolis: `\section{}` makes a section page; `\begin{frame}[standout]` for a closing slide; `[fragile]` for frames with `codebox`.
- `\gldocpostbreak` (the wrapped-line mark) is uncoloured in slides on purpose (see pitfalls).

## 15. Writing your own add-on
Vocabulary that belongs to one system (its components, roles, route guards, the shell of its real pages) goes in an add-on file, not in the core:
- Create `style/<system>.tex` in the project (or keep a master copy in your own repo) and `\input` it in `preamble.tex` / `slides.tex` after the gldoc layer, at the *Optional add-ons* line.
- Components: one `\colorlet` per component from the semantic tokens, plus a pill: `\colorlet{ProjApi}{AccentTwo}`, `\newcommand{\pAPI}{\pill{ProjApi}{white}{API}}`.
- Roles or levels: pills ordered by rank, e.g. `\newcommand{\ADMIN}{\pill{Danger}{white}{ADMIN}}`.
- Page shells: wrap the wireframe kit once per real layout, e.g. `\newcommand{\wfmyapp}[2]{\wfbrowser{14}{#1}{app.example.com}\wfnav{#1}{My App}{#2}{g/MAIN,i/Home,i/Users}}`, and reuse it in every wireframe of that app.
- Mirror the code: note in the file's header which source files it copies (nav lists, rank tables) so it can be re-checked when they change.
