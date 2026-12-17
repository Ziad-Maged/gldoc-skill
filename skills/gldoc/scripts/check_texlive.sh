#!/usr/bin/env bash
# gldoc gate: succeed only when a FULL TeX Live installation is present.
#
# Passes when one of these is installed:
#   - Debian/Ubuntu package   texlive-full            (dpkg)
#   - TUG TeX Live / MacTeX   scheme-full             (tlmgr, non-Debian)
#   - Fedora/RHEL package     texlive-scheme-full     (rpm)
# AND the sanity checks pass: pdflatex, latexmk, kpsewhich and python3 run, the
# TeX Live year is 2023 or later, and every package the gldoc style loads resolves.
#
# Exit 0 = OK (prints one "gldoc: TeX Live full OK" line). Exit 1 = do not use gldoc
# (prints what is missing and how to install it). There is deliberately no override.
# Usage: check_texlive.sh [--quiet]
set -u
quiet=0; [ "${1:-}" = "--quiet" ] && quiet=1
fail=()
say() { [ $quiet -eq 1 ] || echo "$@"; }

# ---------------------------------------------------------------- full scheme
how=""
if command -v dpkg-query >/dev/null 2>&1 &&
   dpkg-query -W -f='${Status}' texlive-full 2>/dev/null | grep -q "install ok installed"; then
  how="Debian package texlive-full $(dpkg-query -W -f='${Version}' texlive-full 2>/dev/null)"
elif command -v tlmgr >/dev/null 2>&1 && ! tlmgr --version 2>&1 | grep -qi debian &&
     tlmgr info --only-installed --data name 2>/dev/null | grep -qx "scheme-full"; then
  how="TeX Live scheme-full ($(tlmgr --version 2>/dev/null | sed -n 's/.*version \([0-9]\{4\}\).*/\1/p' | head -1))"
elif command -v rpm >/dev/null 2>&1 && rpm -q texlive-scheme-full >/dev/null 2>&1; then
  how="rpm package $(rpm -q texlive-scheme-full)"
else
  fail+=("TeX Live full is not installed (no texlive-full package, no tlmgr scheme-full, no texlive-scheme-full rpm)")
fi

# ------------------------------------------------------------------- sanity
for c in pdflatex latexmk kpsewhich python3; do
  command -v "$c" >/dev/null 2>&1 || fail+=("command not found: $c")
done
if command -v pdflatex >/dev/null 2>&1; then
  year=$(pdflatex --version 2>/dev/null | head -1 | grep -oE 'TeX Live [0-9]{4}' | grep -oE '[0-9]{4}')
  if [ -z "$year" ]; then fail+=("pdflatex is not from TeX Live ($(pdflatex --version | head -1))")
  elif [ "$year" -lt 2023 ]; then fail+=("TeX Live $year is too old (need 2023 or later)"); fi
fi
if command -v kpsewhich >/dev/null 2>&1; then
  for f in inter.sty sourcecodepro.sty fontawesome5.sty tcolorbox.sty xltabular.sty pgfplots.sty \
           dirtree.sty imakeidx.sty titlesec.sty fancyhdr.sty listings.sty adjustbox.sty xurl.sty \
           newunicodechar.sty enumitem.sty makecell.sty beamerthememetropolis.sty bookmark.sty; do
    [ -n "$(kpsewhich "$f" 2>/dev/null)" ] || fail+=("LaTeX package file not found: $f")
  done
fi

if [ ${#fail[@]} -gt 0 ]; then
  echo "gldoc: cannot run, TeX Live full is required." >&2
  for m in "${fail[@]}"; do echo "  - $m" >&2; done
  printf '%s\n' "  Install the full TeX Live, then try again:" \
    "    Debian/Ubuntu:  sudo apt install texlive-full" \
    "    Fedora/RHEL:    sudo dnf install texlive-scheme-full" \
    "    TUG installer:  https://tug.org/texlive/  (choose scheme-full), or: tlmgr install scheme-full" \
    "    macOS:          MacTeX (https://tug.org/mactex/), which is scheme-full" >&2
  exit 1
fi

say "gldoc: TeX Live full OK ($how; $(pdflatex --version | head -1))"
# helpers used by the visual check: report, do not fail
for c in pdftoppm pdfinfo pdftotext montage; do
  command -v "$c" >/dev/null 2>&1 || say "gldoc: note: $c not found (poppler-utils / imagemagick); the visual check cannot run"
done
exit 0
