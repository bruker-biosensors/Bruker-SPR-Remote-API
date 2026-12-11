#!/usr/bin/env bash
# Parses a version tag (a SemVer 2.0.0 version with an optional 'v' or 'V' prefix).
#
# Usage: parse_version_tag.sh <version_tag>
#
# On success prints "<version> <is_prerelease>" (e.g. "1.2.3-beta.1 true") to stdout and exits with 0.
# If the tag is not a valid SemVer version, prints an error to stderr and exits with 1.
set -euo pipefail

if [ $# -ne 1 ]; then
  echo "Usage: $0 <version_tag>" >&2
  exit 2
fi

version_tag="$1"

# POSIX ERE version of https://semver.org/#is-there-a-suggested-regular-expression-regex-to-check-a-semver-string
semver_regex='^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-(0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*)(\.(0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*))*)?(\+[0-9A-Za-z-]+(\.[0-9A-Za-z-]+)*)?$'

# The tag may carry an optional 'v' or 'V' prefix, which is not part of the version
version="${version_tag#[vV]}"

if [[ ! "$version" =~ $semver_regex ]]; then
  echo "Tag '$version_tag' is not a valid SemVer (optionally prefixed with v/V)" >&2
  exit 1
fi

# Capture group 4 of the SemVer regex is the prerelease part (including the leading '-'), empty if absent
if [ -n "${BASH_REMATCH[4]}" ]; then is_prerelease=true; else is_prerelease=false; fi

echo "$version $is_prerelease"
