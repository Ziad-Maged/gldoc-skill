#!/usr/bin/env bash
# gldoc build: TeX Live gate -> lint -> optional generators -> latexmk per target -> copy PDFs -> report.
# Usage: tools/build.sh            (every target)
#        tools/build.sh slides     (only the named targets)
# Aux files go to build/ (git-ignored); finished PDFs are copied to the project root.
# The build FAILS (exit 1) on: a latexmk error, any undefined reference, or an overfull hbox over 8pt.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

TARGETS=(@@TARGETS@@)   # main .tex files without the extension; set by the gldoc scaffold
[ $# -gt 0 ] && TARGETS=("$@")

bash tools/check_texlive.sh || exit 1
python3 tools/check_tex.py || { echo "build: fix the check_tex problems first"; exit 1; }
# Project generators (tables or figures computed from the code) go in tools/generate.sh.
if [ -f tools/generate.sh ]; then bash tools/generate.sh || { echo "build: tools/generate.sh failed"; exit 1; }; fi

mkdir -p build/chapters
status=0
for job in "${TARGETS[@]}"; do
  latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build "$job.tex" > "build/$job.out.txt" 2>&1
  rc=$?
  log="build/$job.log"
  pages=$(pdfinfo "build/$job.pdf" 2>/dev/null | awk '/^Pages/{print $2}')
  undef=$(grep -a -cE "LaTeX Warning: (Reference|Citation).*undefined|There were undefined" "$log" 2>/dev/null)
  over=$(grep -a -cE "^Overfull \\\\hbox" "$log" 2>/dev/null)
  big=$(grep -a -oE "^Overfull \\\\hbox \(([0-9.]+)pt" "$log" 2>/dev/null | grep -oE "[0-9.]+" | awk '$1>8' | wc -l)
  printf "build: %-16s exit=%s pages=%s undefined-refs=%s overfull-hbox=%s (over 8pt: %s)\n" \
         "$job" "$rc" "${pages:-?}" "${undef:-?}" "${over:-?}" "$big"
  if [ $rc -ne 0 ]; then
    grep -a -nE "^!" -A8 "$log" | head -30; status=1; continue
  fi
  cp "build/$job.pdf" "$ROOT/$job.pdf"
  if [ "${undef:-0}" -gt 0 ]; then
    grep -a -E "LaTeX Warning: (Reference|Citation).*undefined" "$log" | sort -u | head -10; status=1
  fi
  if [ "$big" -gt 0 ]; then
    grep -a -E "^Overfull \\\\hbox \(([0-9]{2,}|[89])\.[0-9]+pt" -A0 "$log" | head -10
    echo "build: $job has overfull boxes over 8pt (look at the lines above in $log)"; status=1
  fi
done
echo "build: exit=$status"
exit $status
