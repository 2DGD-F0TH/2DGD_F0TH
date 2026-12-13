#!/usr/bin/env bash
set -euo pipefail

SRC_DIR="${1:-./chapters}"
README="${2:-README.md}"

count_tag() {
    grep -rhoEI "\{\{[[:space:]]*$1[[:space:]]*\}\}" "$SRC_DIR" | wc -l
}

n_placeholder=$(count_tag 'placeholder')
n_extend=$(count_tag 'extend')

sed -i.bak -E \
    -e "s#(img\.shields\.io/badge/Placeholders-)[0-9]+#\1${n_placeholder}#" \
    -e "s#(img\.shields\.io/badge/Extension%20Points-)[0-9]+#\1${n_extend}#" \
    "$README"
