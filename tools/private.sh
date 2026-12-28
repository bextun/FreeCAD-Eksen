#!/bin/bash
# Stops if something personal is about to be published: names, home folders, mail addresses.   private.sh [FOLDER]
cd "${1:-$(dirname "$0")/..}" || exit 2
list() { if [ -d .git ]; then git ls-files -co --exclude-standard; else find . -type f; fi | grep -v "^\(./\)\?tools/private.sh$"; }
own=$(id -un)
found=$(list | xargs -d '\n' grep -nIiE "(^|[^A-Za-z0-9_}])/(home|Users)/[a-z]+|\b$own\b|[a-z0-9._-]+@(gmail|hotmail|outlook|yahoo|icloud|proton)|\.ts\.net|ghp_|gho_|github_pat_" -- /dev/null | cut -c1-200)
[ -z "$found" ] || { printf '%s\n' "$found" "personal things in the files above" >&2; exit 1; }
