#!/usr/bin/env bash
# Manage Blokko Hero HQ secret codes in the "Codes" DataStore via Open Cloud.
#
# Usage:
#   tools/codes.sh set     <universeId> <CODE> <itemId> [true|false]   # add, update, or switch off a code
#   tools/codes.sh get     <universeId> <CODE>                         # read one code
#   tools/codes.sh list    <universeId>                                # list all codes
#
# Examples:
#   tools/codes.sh set  1234567890 WRAP26 ShadowBat
#   tools/codes.sh set  1234567890 WRAP26 ShadowBat false   # switch the code off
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
  sed -n '2,12p' "$0"
  exit 1
fi

case "$cmd" in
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
