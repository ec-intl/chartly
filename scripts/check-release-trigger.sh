#!/usr/bin/env bash
# Recover a missed push only for the explicitly selected, reviewed main commit.
set -euo pipefail
test "${GITHUB_REF:-}" = refs/heads/main
case "${GITHUB_EVENT_NAME:-}" in
  push) ;;
  workflow_dispatch)
    test -n "${EXPECTED_RELEASE_SHA:-}"
    test "$EXPECTED_RELEASE_SHA" = "${GITHUB_SHA:?Missing release SHA}"
    ;;
  *) exit 1 ;;
esac
bash scripts/check-release-candidate.sh "${GITHUB_SHA:?Missing release SHA}" --unpublished
