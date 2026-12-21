#!/usr/bin/env bash
# Blokko Hero HQ headless QA - one command before every publish.
#
#   tests/run_qa.sh              # self-test, then HEAD (baseline) and the working tree (marks NEW findings)
#   tests/run_qa.sh --quick      # working tree only
#   tests/run_qa.sh --rev abc123 # a specific commit only
#   tests/run_qa.sh --sim 60     # simulate 60 fake seconds instead of 20
#
# Output: tests/out/<label>.md and .json (gitignored). Exit code 1 if the
# working tree (or --rev) has any P0 finding, a build step crashed, or the
# self-test failed.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJ="$(cd "$HERE/.." && pwd)"
OUT="$HERE/out"
mkdir -p "$OUT"

MODE=both
REV=""
SIM=20
while [ $# -gt 0 ]; do
	case "$1" in
	--quick) MODE=wt ;;
	--rev) MODE=rev; REV="$2"; shift ;;
	--sim) SIM="$2"; shift ;;
	-h | --help) sed -n '2,12p' "$0"; exit 0 ;;
	*) echo "unknown option $1" >&2; exit 2 ;;
	esac
	shift
done

# --- tools -------------------------------------------------------------------
find_lune() {
	if [ -n "${LUNE:-}" ] && [ -x "$LUNE" ]; then echo "$LUNE"; return; fi
	if [ -x "$HERE/.tools/bin/lune" ]; then echo "$HERE/.tools/bin/lune"; return; fi
	if command -v lune >/dev/null 2>&1; then
		# The harness needs lune >= 0.10 (roblox.implementMethod, luau.load environments).
		local v; v="$(lune --version | awk '{print $2}')"
		case "$v" in 0.[0-9].* ) ;; *) command -v lune; return ;; esac
	fi
	return 1
}
LUNE_BIN="$(find_lune || true)"
if [ -z "$LUNE_BIN" ]; then
	echo "lune not found; installing lune 0.11.2 into tests/.tools (needs cargo, ~5 min) ..."
	cargo install lune --version 0.11.2 --locked --root "$HERE/.tools"
	LUNE_BIN="$HERE/.tools/bin/lune"
fi
command -v rojo >/dev/null 2>&1 || { echo "rojo not found (cargo install rojo --version 7.8.1, or aftman/rokit)" >&2; exit 2; }

# --- helpers -----------------------------------------------------------------
build_place() { # <project dir> <out file>
	(cd "$1" && rojo build default.project.json -o "$2" >/dev/null)
}
run_qa() { # <label> <project dir> [baseline]
	local label="$1" dir="$2" base="${3:-}"
	local place="$OUT/$label.rbxl"
	build_place "$dir" "$place"
	local extra=()
	if [ -n "$base" ]; then extra+=(--baseline "$base"); fi
	(cd "$HERE" && "$LUNE_BIN" run qa_world.luau -- --place "$place" --src "$dir/src" \
		--label "$label" --out "$OUT" --sim "$SIM" "${extra[@]}")
}
export_rev() { # <rev> <dest>: the project as it is in a commit
	local rev="$1" dest="$2"
	local top; top="$(git -C "$PROJ" rev-parse --show-toplevel)"
	local rel="${PROJ#"$top"/}"
	rm -rf "$dest"; mkdir -p "$dest"
	git -C "$top" archive "$rev" "$rel" | tar -x -C "$dest"
	echo "$dest/$rel"
}

# --- run ---------------------------------------------------------------------
status=0
build_place "$PROJ" "$OUT/selftest.rbxl"
if ! (cd "$HERE" && "$LUNE_BIN" run selftest.luau -- --place "$OUT/selftest.rbxl" --src "$PROJ/src" > "$OUT/selftest.txt" 2>&1); then
	cat "$OUT/selftest.txt"
	echo "SELF-TEST FAILED: the checks themselves are broken; fix tests/ first." >&2
	status=1
else
	echo "[QA] self-test OK"
fi

case "$MODE" in
wt)
	run_qa wt "$PROJ" || status=1
	;;
rev)
	dir="$(export_rev "$REV" "$OUT/rev_src")"
	run_qa "rev_$(git -C "$PROJ" rev-parse --short "$REV")" "$dir" || status=1
	;;
both)
	dir="$(export_rev HEAD "$OUT/head_src")"
	run_qa head "$dir" || true # HEAD is only the baseline; its exit code doesn't gate
	run_qa wt "$PROJ" "$OUT/head.json" || status=1
	;;
esac
exit $status
