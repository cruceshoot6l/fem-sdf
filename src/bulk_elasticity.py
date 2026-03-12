"""Minimal 2D linear elasticity utilities for the STEP2 bulk demo."""

from __future__ import annotations

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import spsolve


def generate_structured_mesh(length_x: float, length_y: float, nx: int, ny: int) -> dict:
    """Create a rectangular structured mesh split into CST triangles."""
    x_coords = np.linspace(0.0, length_x, nx + 1)
    y_coords = np.linspace(0.0, length_y, ny + 1)
    xx, yy = np.meshgrid(x_coords, y_coords, indexing="xy")
    nodes = np.column_stack([xx.ravel(), yy.ravel()])

    elements = []
    for j in range(ny):
        for i in range(nx):
            n0 = j * (nx + 1) + i
            n1 = n0 + 1
            n2 = n0 + (nx + 1)
            n3 = n2 + 1
            elements.append([n0, n1, n3])
            elements.append([n0, n3, n2])

    boundary_nodes = {
        "left": np.flatnonzero(np.isclose(nodes[:, 0], 0.0)),
        "right": np.flatnonzero(np.isclose(nodes[:, 0], length_x)),
        "bottom": np.flatnonzero(np.isclose(nodes[:, 1], 0.0)),
        "top": np.flatnonzero(np.isclose(nodes[:, 1], length_y)),
    }
    return {
        "nodes": nodes,
        "elements": np.asarray(elements, dtype=int),
        "boundary_nodes": boundary_nodes,
    }


def constitutive_matrix(
    young_modulus: float, poisson_ratio: float, model: str = "plane_stress"
) -> np.ndarray:
    """Build the isotropic constitutive matrix."""
    if model != "plane_stress":
        raise ValueError(f"Unsupported material model: {model}")

    factor = young_modulus / (1.0 - poisson_ratio**2)
    return factor * np.array(
        [
            [1.0, poisson_ratio, 0.0],
            [poisson_ratio, 1.0, 0.0],
            [0.0, 0.0, 0.5 * (1.0 - poisson_ratio)],
        ]
    )


def _compute_cst_kinematics(node_coords: np.ndarray) -> tuple[np.ndarray, float]:
    matrix = np.array(
        [
            [1.0, node_coords[0, 0], node_coords[0, 1]],
            [1.0, node_coords[1, 0], node_coords[1, 1]],
            [1.0, node_coords[2, 0], node_coords[2, 1]],
        ]
    )
    area = 0.5 * np.linalg.det(matrix)
    if area <= 0.0:
        raise ValueError("Triangle area must be positive.")

    b = np.array(
        [
            node_coords[1, 1] - node_coords[2, 1],
            node_coords[2, 1] - node_coords[0, 1],
            node_coords[0, 1] - node_coords[1, 1],
        ]
    )
    c = np.array(
        [
            node_coords[2, 0] - node_coords[1, 0],
            node_coords[0, 0] - node_coords[2, 0],
            node_coords[1, 0] - node_coords[0, 0],
        ]
    )

    B = np.zeros((3, 6))
    B[0, 0::2] = b
    B[1, 1::2] = c
    B[2, 0::2] = c
    B[2, 1::2] = b
    B /= 2.0 * area
    return B, area


def assemble_stiffness(
    nodes: np.ndarray,
    elements: np.ndarray,
    young_modulus: float,
    poisson_ratio: float,
    thickness: float = 1.0,
    material_model: str = "plane_stress",
) -> csr_matrix:
    """Assemble the global sparse stiffness matrix."""
    num_dofs = 2 * nodes.shape[0]
    D = constitutive_matrix(young_modulus, poisson_ratio, model=material_model)
    rows = []
    cols = []
    data = []

    for element in elements:
        node_coords = nodes[element]
        B, area = _compute_cst_kinematics(node_coords)
        ke = thickness * area * (B.T @ D @ B)
        dofs = np.repeat(2 * element, 2) + np.tile([0, 1], 3)

        for local_i, global_i in enumerate(dofs):
            for local_j, global_j in enumerate(dofs):
                rows.append(global_i)
                cols.append(global_j)
                data.append(ke[local_i, local_j])

    return csr_matrix((data, (rows, cols)), shape=(num_dofs, num_dofs))


def apply_dirichlet_bc(
    stiffness_matrix: csr_matrix,
    force_vector: np.ndarray,
    prescribed_dofs: np.ndarray,
    prescribed_values: np.ndarray,
) -> tuple[csr_matrix, np.ndarray]:
    """Apply displacement boundary conditions by row and column elimination."""
    rhs = np.array(force_vector, dtype=float, copy=True)
    constrained_matrix = stiffness_matrix.tocsc()
    rhs -= constrained_matrix[:, prescribed_dofs] @ prescribed_values

    modified_matrix = constrained_matrix.tolil(copy=True)
    for dof, value in zip(prescribed_dofs, prescribed_values):
        modified_matrix[dof, :] = 0.0
        modified_matrix[:, dof] = 0.0
        modified_matrix[dof, dof] = 1.0
        rhs[dof] = value

    return modified_matrix.tocsr(), rhs


def solve_linear_elasticity(
    length_x: float,
    length_y: float,
    nx: int,
    ny: int,
    young_modulus: float,
    poisson_ratio: float,
    thickness: float,
    loading_mode: str,
    prescribed_displacement: float,
    material_model: str = "plane_stress",
    case_name: str = "step2_2d_bulk_demo",
) -> dict:
    """Solve the minimal 2D linear elasticity boundary value problem."""
    mesh_data = generate_structured_mesh(length_x, length_y, nx, ny)
    nodes = mesh_data["nodes"]
    elements = mesh_data["elements"]
    boundary_nodes = mesh_data["boundary_nodes"]

    stiffness_matrix = assemble_stiffness(
        nodes=nodes,
        elements=elements,
        young_modulus=young_modulus,
        poisson_ratio=poisson_ratio,
        thickness=thickness,
        material_model=material_model,
    )
    force_vector = np.zeros(2 * nodes.shape[0])

    if loading_mode != "right_edge_x_displacement":
        raise ValueError(f"Unsupported loading mode: {loading_mode}")

    prescribed_dofs = []
    prescribed_values = []

    for node_id in boundary_nodes["left"]:
        prescribed_dofs.extend([2 * node_id, 2 * node_id + 1])
        prescribed_values.extend([0.0, 0.0])

    for node_id in boundary_nodes["right"]:
        prescribed_dofs.append(2 * node_id)
        prescribed_values.append(prescribed_displacement)

    system_matrix, system_rhs = apply_dirichlet_bc(
        stiffness_matrix=stiffness_matrix,
        force_vector=force_vector,
        prescribed_dofs=np.asarray(prescribed_dofs, dtype=int),
        prescribed_values=np.asarray(prescribed_values, dtype=float),
    )

    displacement_vector = spsolve(system_matrix, system_rhs)
    nodal_displacements = displacement_vector.reshape((-1, 2))
    element_response = compute_element_strain_stress(
        nodes=nodes,
        elements=elements,
        nodal_displacements=nodal_displacements,
        young_modulus=young_modulus,
        poisson_ratio=poisson_ratio,
        material_model=material_model,
    )
    displacement_magnitude = np.linalg.norm(nodal_displacements, axis=1)
    strain_energy = float(0.5 * displacement_vector @ (stiffness_matrix @ displacement_vector))

    return {
        "case_name": case_name,
        "nodes": nodes,
        "elements": elements,
        "boundary_nodes": boundary_nodes,
        "displacement_vector": displacement_vector,
        "nodal_displacements": nodal_displacements,
        "displacement_magnitude": displacement_magnitude,
        "element_strain": element_response["strain"],
        "element_stress": element_response["stress"],
        "element_area": element_response["area"],
        "strain_energy": strain_energy,
        "material": {
            "E": float(young_modulus),
            "nu": float(poisson_ratio),
            "thickness": float(thickness),
            "model": material_model,
        },
        "mesh": {
            "nx": int(nx),
            "ny": int(ny),
            "element_type": "CST",
        },
        "domain": {
            "Lx": float(length_x),
            "Ly": float(length_y),
        },
        "loading": {
            "mode": loading_mode,
            "prescribed_displacement": float(prescribed_displacement),
        },
    }


def compute_element_strain_stress(
    nodes: np.ndarray,
    elements: np.ndarray,
    nodal_displacements: np.ndarray,
    young_modulus: float,
    poisson_ratio: float,
    material_model: str = "plane_stress",
) -> dict:
    """Compute CST element strain and stress from nodal displacements."""
    D = constitutive_matrix(young_modulus, poisson_ratio, model=material_model)
    strain = np.zeros((elements.shape[0], 3))
    stress = np.zeros((elements.shape[0], 3))
    area = np.zeros(elements.shape[0])

    for index, element in enumerate(elements):
        B, area[index] = _compute_cst_kinematics(nodes[element])
        element_displacements = nodal_displacements[element].reshape(-1)
        strain[index] = B @ element_displacements
        stress[index] = D @ strain[index]

    return {"strain": strain, "stress": stress, "area": area}


def compute_summary_metrics(solution: dict) -> dict:
    """Extract scalar metrics and JSON-safe metadata from a solution state."""
    displacement_magnitude = solution["displacement_magnitude"]
    return {
        "case_name": solution["case_name"],
        "num_nodes": int(solution["nodes"].shape[0]),
        "num_elements": int(solution["elements"].shape[0]),
        "max_displacement": float(np.max(displacement_magnitude)),
        "mean_displacement": float(np.mean(displacement_magnitude)),
        "strain_energy": float(solution["strain_energy"]),
        "material": solution["material"],
        "mesh": solution["mesh"],
        "domain": solution["domain"],
        "loading": solution["loading"],
    }
