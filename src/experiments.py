from pathlib import Path

import pandas as pd

from .bulk_elasticity import compute_summary_metrics, solve_linear_elasticity
from .config import get_config
from .io_utils import ensure_dir
from .postprocess import (
    plot_deformed_mesh,
    plot_displacement_magnitude,
    save_summary_json,
)


def list_planned_experiments():
    return [
        "2D sanity contact case",
        "mesh-swap bias test",
        "3D sphere contact benchmark",
    ]


def run_step2_2d_bulk_demo(output_dir: str) -> dict:
    """Run the minimal 2D bulk elasticity demo and write result artifacts."""
    config = get_config()
    target_dir = ensure_dir(output_dir or config.output_dir)
    solution = solve_linear_elasticity(
        length_x=config.domain.Lx,
        length_y=config.domain.Ly,
        nx=config.mesh.nx,
        ny=config.mesh.ny,
        young_modulus=config.material.E,
        poisson_ratio=config.material.nu,
        thickness=config.material.thickness,
        loading_mode=config.loading.mode,
        prescribed_displacement=config.loading.prescribed_displacement,
        material_model=config.material.model,
        case_name="step2_2d_bulk_right_edge_displacement",
    )
    summary = compute_summary_metrics(solution)

    plot_deformed_mesh(
        nodes=solution["nodes"],
        elements=solution["elements"],
        nodal_displacements=solution["nodal_displacements"],
        output_path=target_dir / "undeformed_vs_deformed.png",
    )
    plot_displacement_magnitude(
        nodes=solution["nodes"],
        elements=solution["elements"],
        nodal_displacements=solution["nodal_displacements"],
        output_path=target_dir / "displacement_magnitude.png",
    )
    save_summary_json(summary, target_dir / "summary.json")

    node_table = pd.DataFrame(
        {
            "node_id": range(solution["nodes"].shape[0]),
            "x": solution["nodes"][:, 0],
            "y": solution["nodes"][:, 1],
            "ux": solution["nodal_displacements"][:, 0],
            "uy": solution["nodal_displacements"][:, 1],
            "displacement_magnitude": solution["displacement_magnitude"],
        }
    )
    node_table.to_csv(Path(target_dir) / "node_displacements.csv", index=False)
    return summary
