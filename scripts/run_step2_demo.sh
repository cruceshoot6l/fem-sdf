#!/usr/bin/env bash
set -eu

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

resolve_python() {
  if python -c "import importlib; [importlib.import_module(name) for name in ('numpy', 'scipy', 'matplotlib', 'pandas', 'yaml')]" >/dev/null 2>&1; then
    printf '%s\n' "python"
    return 0
  fi

  if py -3 -c "import importlib; [importlib.import_module(name) for name in ('numpy', 'scipy', 'matplotlib', 'pandas', 'yaml')]" >/dev/null 2>&1; then
    printf '%s\n' "py -3"
    return 0
  fi

  if python3 -c "import importlib; [importlib.import_module(name) for name in ('numpy', 'scipy', 'matplotlib', 'pandas', 'yaml')]" >/dev/null 2>&1; then
    printf '%s\n' "python3"
    return 0
  fi

  if cmd.exe /c python -c "import importlib; [importlib.import_module(name) for name in ('numpy', 'scipy', 'matplotlib', 'pandas', 'yaml')]" >/dev/null 2>&1; then
    printf '%s\n' "cmd.exe /c python"
    return 0
  fi

  if cmd.exe /c py -3 -c "import importlib; [importlib.import_module(name) for name in ('numpy', 'scipy', 'matplotlib', 'pandas', 'yaml')]" >/dev/null 2>&1; then
    printf '%s\n' "cmd.exe /c py -3"
    return 0
  fi

  return 1
}

PYTHON_BIN="$(resolve_python)" || {
  printf 'Unable to find a Python interpreter in PATH.\n' >&2
  exit 1
}

printf 'Running STEP2 2D bulk elasticity demo...\n'
cd "${ROOT_DIR}"
${PYTHON_BIN} -m src.main --run-step2
printf 'STEP2 demo finished successfully.\n'
