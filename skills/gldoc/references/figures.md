# Figures: what to draw and how

The style is **visual-first**: every new concept gets a figure, and prose explains what the figure can't. Readers of these documents (developers and stakeholders) have asked for "as many visuals as possible".

## Which visual for which concept
| The reader needs to understand… | Draw |
|---|---|
| What the pieces are and who talks to whom | Architecture: `box`/`svc`/`store`/`muted` nodes, `cluster` groups, `aflow`/`bflow`/`async` arrows, `num` dots for the order of steps |
| A request or protocol over time | Sequence diagram (`\seqhead` kit) |
| Something with a lifecycle (order, session, device, gate) | State machine (`state*`, `trans`) |
| The data model | ER (`\erent`, `rel`), one figure per domain plus an overview |
| A branching rule | Decision tree (`decision` diamonds, `gflow`/`rflow` for yes/no) |
| Who may do what | Matrix table with `\yes`/`\no`, or a heatmap of filled cells |
| A screen | Wireframe (wireframe kit) with numbered callouts and a `wflegend` naming the component files |
| Where code lives | `dirtree` with `\DTcomment` annotations |
| Sizes, counts, trends | pgfplots chart (numbers from a named command; the caption names it) |
| A plan | `\phasecard`s, a status table with `\NOTSTARTED`/`\INPROGRESS`/`\DONE`, or a timeline |
| A legend for the reader | Front matter "Visual language" table and the shapes figure (already in the scaffold) |

## The figure pattern (document)
```latex
\begin{figure}[htbp]          % [H] for wireframes and in chapters full of them (see pitfalls)
\centering
\begin{adjustbox}{max width=\linewidth}
\begin{tikzpicture}
  ...
\end{tikzpicture}
\end{adjustbox}
\caption{One sentence saying what the figure shows; name the command behind any number.}
\label{fig:short-name}
\end{figure}
```
- Use the `adjustbox` **environment**, not `\resizebox` (catcodes survive).
- Lay the picture out for about 17 cm before scaling. Below ~75 % it becomes unreadable: split the figure instead of shrinking it.
- Edge labels: `node[lbl,above]` on the path; `lblc` inside clusters.
- Captions may hold `\code` and pills (robust), never `\index`.
- Labels: `fig:`, `tab:`, `sec:`, `ch:`, `app:` prefixes; one label per figure, unique (the lint checks).

## Wireframe recipe
```latex
\begin{figure}[H]
\centering
\begin{adjustbox}{max width=\linewidth}
\begin{tikzpicture}
  \wfbrowser{14}{8.6}{app.example.com/users}
  \wfnav{8.1}{Example Admin}{Users}{g/PEOPLE,i/Users,i/Teams,g/SYSTEM,i/Settings}
  \wfheader{3.3}{14}{8.1}{Users}{Everyone who can sign in}
  \wfbtn{13.7}{6.85}{+ New user}
  \wfcard{3.6}{0.4}{13.7}{5.9}
  \wfthead{3.6}{13.7}{5.6}{3.8/User,7.2/Role,12/Actions}
  \wfcallout{1}{3.0}{7.65}\wfcallout{2}{13.85}{6.85}
\end{tikzpicture}
\end{adjustbox}
\vspace{2pt}
{\small\begin{wflegend}
  \item \code{Sidebar.tsx}: navigation; the active page is highlighted.
  \item \code{UsersPage.tsx}: the primary action.
\end{wflegend}}
\caption{The Users page.}
\wfpage{admin}{/users}
\label{fig:wf-users}
\end{figure}
```
- Use the real on-screen labels (read them from the code or locale files), and fictional example data (`sara`, `ABCD-xxxx-…`), never real users, keys or hosts.
- Put callout dots on empty space next to the element, never on top of text.
- Long legends that must break across pages go after `\end{figure}` instead of inside it.

## Sequence recipe
```latex
\seqhead{c}{0}{Browser}{\faDesktop}{box}
\seqhead{s}{6}{API}{\faServer}{svc}
\foreach \n in {c,s} {\seqlife{\n}{-4.2}}
\seqmsg{c}{s}{-1.3}{\code{POST /api/login}}
\seqself{s}{-1.9}{check the password}
\seqmsg[ret]{s}{c}{-3.2}{200 + cookie}
```
Self-call text extends about 2.5 units right of the lifeline: keep `\seqnote`s out of that strip.

## Slides
- One idea per frame; the figure first, at most one short callout under it.
- `\gldocfig{0.7\textheight}{\begin{tikzpicture}…\end{tikzpicture}}`.
- Reuse the document's figure code when a deck accompanies a document (copy the `tikzpicture`, not the `figure` wrapper).

## Visual check (after every build)
```bash
S=<session scratchpad>
pdftoppm -png -r 60 -f <first> -l <last> doc.pdf $S/p
montage $S/p-*.png -tile 5x3 -geometry +3+3 $S/m.png      # then open $S/m.png
pdftoppm -png -r 110 -f <n> -l <n> doc.pdf $S/z           # zoom on every new dense figure
```
Look for: labels overlapping lines or other labels, text running out of boxes, callout dots covering text, figures scaled below ~75 %, tables past the margin, pills overflowing narrow columns, a heading left alone at the bottom of a page, hyphenated titles. Fix and rebuild until clean. Images go to the scratchpad, never into the project.
