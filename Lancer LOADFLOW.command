#!/bin/zsh
set -u
cd "${0:A:h}" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"

if ! command -v python3 >/dev/null || ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
    print -u2 "LOADFLOW nécessite Python 3.11 ou plus récent."
    exit 1
fi

exec python3 -m loadflow config.json --watch --open "$@"
