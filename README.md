# paper1_dual_sdf_contact

This is the minimal implementation scaffold for the first frictionless dual-SDF contact paper.

Current stage: project initialization only. No contact algorithm, SDF method, FEM solver, active-set method, or final numerical results are implemented in this step.

## Repository layout

- `manuscript/`: minimal LaTeX manuscript scaffold and bibliography placeholders
- `src/`: minimal Python package with config, CLI entrypoint, and placeholders
- `scripts/`: bootstrap and step-1 verification scripts
- `mesh/`: mesh asset placeholder directory
- `data/`: raw, cache, and results directories
- `notes/`: short derivation and TODO notes

## Bootstrap

Run:

```bash
bash scripts/run_bootstrap.sh
```

This calls `python -m src.main` and prints the current project scaffold status.

## Step-1 verification

Run:

```bash
bash scripts/verify_step1.sh
```

The verification script checks the required structure, Python entrypoint, and manuscript section scaffold.

## Step-2 bulk elasticity demo

STEP2 adds a real 2D small-strain linear elasticity placeholder based on a structured rectangular mesh, CST triangular elements, sparse assembly, and Matplotlib postprocessing.

This step produces:

- a solved 2D bulk elasticity displacement field
- `summary.json`
- `node_displacements.csv`
- `undeformed_vs_deformed.png`
- `displacement_magnitude.png`

It still does not implement contact, dual-SDF gap evaluation, active-set logic, or any SDF pipeline.

## Run STEP2

Run:

```bash
bash scripts/run_step2_demo.sh
```

Or directly:

```bash
python -m src.main --run-step2
```

The default output directory is `data/results/step2_2d_bulk/`.

## Verify STEP2

Run:

```bash
bash scripts/verify_step2.sh
```

The verification script runs the demo, checks generated files, validates `summary.json`, and confirms the numerical outputs are finite.
