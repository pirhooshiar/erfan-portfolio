#!/usr/bin/env bash
# Manage Blokko Hero HQ secret codes in the "Codes" DataStore via Open Cloud.
#
# Usage:
#   tools/codes.sh set       <universeId> <CODE> <itemId> [true|false]          # item code (add, update, switch off)
#   tools/codes.sh set-glow  <universeId> <CODE> <glow> [true|false]            # +Glow only (1-1000)
#   tools/codes.sh set-quest <universeId> <CODE> <questId> [glow] [true|false]  # unlock a quest chapter (+ optional Glow)
#   tools/codes.sh get       <universeId> <CODE>                                # read one code
#   tools/codes.sh list      <universeId>                                       # list all codes
#
# Examples:
#   tools/codes.sh set       1234567890 WRAP26 ShadowBat
#   tools/codes.sh set       1234567890 WRAP26 ShadowBat false   # switch the code off
#   tools/codes.sh set-glow  1234567890 CHEER50 50
#   tools/codes.sh set-quest 1234567890 CLICK26 MaxClick 50
#
# The API key is read from ROBLOX_API_KEY. In the Claude cloud environment the
# network proxy injects the real key for apis.roblox.com, so any placeholder works there.
# Codes must be UPPERCASE letters and numbers (3-20 chars), matching what the game expects.
# The game caches codes for about 60 seconds, so a change goes live within a minute.

set -euo pipefail

API_KEY="${ROBLOX_API_KEY:-proxy-injected}"
BASE="https://apis.roblox.com/cloud/v2/universes"
STORE="Codes"

cmd="${1:-}"
universe="${2:-}"

if [[ -z "$cmd" || -z "$universe" ]]; then
  sed -n '2,16p' "$0"
  exit 1
fi

check_code() {
  if [[ ! "$1" =~ ^[A-Z0-9]{3,20}$ ]]; then
    echo "CODE must be 3-20 UPPERCASE letters/numbers" >&2
    exit 1
  fi
}
check_active() {
  if [[ "$1" != "true" && "$1" != "false" ]]; then
    echo "active must be true or false" >&2
    exit 1
  fi
}
check_glow() {
  if [[ ! "$1" =~ ^[0-9]{1,4}$ ]] || (( $1 < 1 || $1 > 1000 )); then
    echo "glow must be a whole number from 1 to 1000" >&2
    exit 1
  fi
}
put_code() { # <CODE> <json value>
  # PATCH with allowMissing=true creates the entry if it does not exist yet.
  curl -sS -X PATCH \
    "$BASE/$universe/data-stores/$STORE/entries/$1?allowMissing=true" \
    -H "x-api-key: $API_KEY" \
    -H "Content-Type: application/json" \
    --data "{\"value\": $2}"
  echo
}

case "$cmd" in
  set-glow)
    code="${3:?CODE required}"
    glow="${4:?glow required}"
    active="${5:-true}"
    check_code "$code"; check_glow "$glow"; check_active "$active"
    put_code "$code" "{\"glow\": $glow, \"active\": $active}"
    ;;
  set-quest)
    code="${3:?CODE required}"
    quest="${4:?questId required}"
    glow="${5:-0}"
    active="${6:-true}"
    check_code "$code"; check_active "$active"
    if [[ ! "$quest" =~ ^[A-Za-z0-9]{1,40}$ ]]; then
      echo "questId must be letters/numbers (as in src/shared/Quests.luau)" >&2
      exit 1
    fi
    if [[ "$glow" == "0" ]]; then
      put_code "$code" "{\"questId\": \"$quest\", \"active\": $active}"
    else
      check_glow "$glow"
      put_code "$code" "{\"questId\": \"$quest\", \"glow\": $glow, \"active\": $active}"
    fi
    ;;
  set)
    code="${3:?CODE required}"
    item="${4:?itemId required}"
    active="${5:-true}"
    if [[ ! "$code" =~ ^[A-Z0-9]{3,20}$ ]]; then
      echo "CODE must be 3-20 UPPERCASE letters/numbers" >&2
      exit 1
    fi
    if [[ "$active" != "true" && "$active" != "false" ]]; then
      echo "active must be true or false" >&2
      exit 1
    fi
    # PATCH with allowMissing=true creates the entry if it does not exist yet.
    curl -sS -X PATCH \
      "$BASE/$universe/data-stores/$STORE/entries/$code?allowMissing=true" \
      -H "x-api-key: $API_KEY" \
      -H "Content-Type: application/json" \
      --data "{\"value\": {\"itemId\": \"$item\", \"active\": $active}}"
    echo
    ;;
  get)
    code="${3:?CODE required}"
    curl -sS "$BASE/$universe/data-stores/$STORE/entries/$code" -H "x-api-key: $API_KEY"
    echo
    ;;
  list)
    curl -sS "$BASE/$universe/data-stores/$STORE/entries?maxPageSize=100" -H "x-api-key: $API_KEY"
    echo
    ;;
  *)
    echo "Unknown command: $cmd" >&2
    exit 1
    ;;
esac
