#!/usr/bin/env bash
set -eu

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

resolve_python() {
  if command -v python >/dev/null 2>&1; then
    printf '%s\n' "python"
    return 0
  fi

  if command -v python3 >/dev/null 2>&1; then
    printf '%s\n' "python3"
    return 0
  fi

  if command -v py >/dev/null 2>&1; then
    printf '%s\n' "py -3"
    return 0
  fi

  return 1
}

PYTHON_BIN="$(resolve_python)" || {
  printf 'Unable to find a Python interpreter in PATH.\n' >&2
  exit 1
}

printf 'Initializing paper1_dual_sdf_contact step1 scaffold...\n'
cd "${ROOT_DIR}"
${PYTHON_BIN} -m src.main
