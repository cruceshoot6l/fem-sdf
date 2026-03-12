#!/usr/bin/env bash
set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

status=0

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

fail() {
  printf 'CHECK FAILED: %s\n' "$1"
  status=1
}

check_dir() {
  if [ ! -d "$1" ]; then
    fail "missing directory: $1"
  fi
}

check_file() {
  if [ ! -f "$1" ]; then
    fail "missing file: $1"
  fi
}

cd "${ROOT_DIR}" || exit 1

required_dirs=(
  "manuscript"
  "manuscript/figures"
  "mesh"
  "src"
  "scripts"
  "data/raw"
  "data/cache"
  "data/results"
  "notes"
)

required_files=(
  "README.md"
  ".gitignore"
  "environment.yml"
  "pyproject.toml"
  "manuscript/main.tex"
  "manuscript/refs.bib"
  "mesh/.gitkeep"
  "src/__init__.py"
  "src/config.py"
  "src/main.py"
  "src/io_utils.py"
  "src/experiments.py"
  "scripts/run_bootstrap.sh"
  "scripts/verify_step1.sh"
  "data/raw/.gitkeep"
  "data/cache/.gitkeep"
  "data/results/.gitkeep"
  "notes/derivation.md"
  "notes/todo.md"
)

for dir_path in "${required_dirs[@]}"; do
  check_dir "${dir_path}"
done

for file_path in "${required_files[@]}"; do
  check_file "${file_path}"
done

PYTHON_BIN="$(resolve_python)" || fail "unable to find a Python interpreter in PATH"

if [ "${status}" -eq 0 ] && ! ${PYTHON_BIN} -m src.main >/dev/null 2>&1; then
  fail "python entrypoint failed: ${PYTHON_BIN} -m src.main"
fi

required_sections=(
  '\section{Introduction}'
  '\section{Related Work}'
  '\section{Symmetric Dual-SDF Gap Formulation}'
  '\section{Discretization and Active-Set Strategy}'
  '\section{Numerical Examples}'
  '\section{Conclusions}'
)

for section in "${required_sections[@]}"; do
  if ! grep -Fq "${section}" manuscript/main.tex; then
    fail "missing section in manuscript/main.tex: ${section}"
  fi
done

if [ "${status}" -eq 0 ]; then
  printf 'STEP1_VERIFICATION: PASS\n'
  exit 0
fi

printf 'STEP1_VERIFICATION: FAIL\n'
exit 1
