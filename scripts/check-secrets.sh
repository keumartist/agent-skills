#!/usr/bin/env bash
# Scan files that git would commit for secrets and personal data. Exit 1 on a hit.
# Usage: scripts/check-secrets.sh
# As a hook: ln -s ../../scripts/check-secrets.sh .git/hooks/pre-commit
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
PAT='AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-ant-[A-Za-z0-9_-]{20,}|sk-[A-Za-z0-9]{32,}|xox[baprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{35}|-----BEGIN [A-Z ]*PRIVATE KEY-----|/Users/[a-z][a-z0-9._-]+/|/home/[a-z][a-z0-9._-]+/|[A-Za-z0-9._%+-]+@(gmail|naver|kakao|daum|hanmail|outlook|hotmail|icloud)\.[a-z.]+'
# Extra patterns of your own (hostnames, internal names) go in .secrets-extra, one regex per line. That file is git-ignored.
if [ -f .secrets-extra ]; then PAT="$PAT|$(grep -v '^[[:space:]]*$' .secrets-extra | paste -sd'|' -)"; fi
ALLOW='/Users/(you|me|name|username|user|alice|bob|jesse|runner)/|/home/(user|you|ubuntu|runner|node|username)/|@users\.noreply\.github\.com'
hits="$(git ls-files -co --exclude-standard -z | grep -zv -e '\.woff2$' -e '^scripts/check-secrets\.sh$' \
  | xargs -0 grep -nIE "$PAT" 2>/dev/null | grep -vE "$ALLOW" || true)"
bad="$(git ls-files -co --exclude-standard | grep -E '(^|/)(\.env(\..*)?|.*\.pem|id_rsa.*|credentials\.json|settings\.local\.json)$' || true)"
if [ -n "$hits$bad" ]; then
  echo "POSSIBLE SECRETS OR PERSONAL DATA:"
  [ -n "$bad" ] && echo "$bad"
  echo "$hits" | cut -c1-220
  exit 1
fi
echo "check-secrets: clean"
