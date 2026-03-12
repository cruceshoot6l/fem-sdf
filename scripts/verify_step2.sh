#!/usr/bin/env bash
set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

status=0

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

fail() {
  printf 'CHECK FAILED: %s\n' "$1"
  status=1
}

check_file() {
  if [ ! -f "$1" ]; then
    fail "missing file: $1"
  fi
}

cd "${ROOT_DIR}" || exit 1

check_file "src/bulk_elasticity.py"
check_file "src/postprocess.py"

PYTHON_BIN="$(resolve_python)" || fail "unable to find a Python interpreter in PATH"

if [ "${status}" -eq 0 ] && ! ${PYTHON_BIN} -m src.main --run-step2 >/dev/null 2>&1; then
  fail "STEP2 solver failed to run"
fi

check_file "data/results/step2_2d_bulk/summary.json"
check_file "data/results/step2_2d_bulk/undeformed_vs_deformed.png"
check_file "data/results/step2_2d_bulk/displacement_magnitude.png"
check_file "data/results/step2_2d_bulk/node_displacements.csv"

if [ "${status}" -eq 0 ]; then
  if ! ${PYTHON_BIN} -c "import json, math, sys; data=json.load(open(sys.argv[1], encoding='utf-8')); required_scalar=['num_nodes','num_elements','max_displacement','mean_displacement','strain_energy']; required_object=['case_name','material','mesh']; missing=[field for field in required_object + required_scalar if field not in data]; assert not missing, f'missing field: {missing[0]}'; [(_ for _ in ()).throw(AssertionError(f'non-finite value: {field}')) if not math.isfinite(float(data[field])) else None for field in required_scalar]; assert int(data['num_nodes']) > 0, 'num_nodes must be positive'; assert int(data['num_elements']) > 0, 'num_elements must be positive'; assert float(data['max_displacement']) > 0.0, 'max_displacement must be positive'; assert float(data['strain_energy']) >= 0.0, 'strain_energy must be non-negative'" "data/results/step2_2d_bulk/summary.json" >/dev/null 2>&1
  then
    fail "summary.json validation failed"
  fi
fi

if [ "${status}" -eq 0 ]; then
  printf 'STEP2_VERIFICATION: PASS\n'
  exit 0
fi

printf 'STEP2_VERIFICATION: FAIL\n'
exit 1
