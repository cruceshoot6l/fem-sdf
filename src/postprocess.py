"""Minimal plotting and output helpers for the STEP2 bulk elasticity demo."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.tri import Triangulation

from .io_utils import ensure_dir


def _triangulation(nodes: np.ndarray, elements: np.ndarray) -> Triangulation:
    return Triangulation(nodes[:, 0], nodes[:, 1], elements)


def _deformation_scale(nodes: np.ndarray, nodal_displacements: np.ndarray) -> float:
    max_displacement = np.linalg.norm(nodal_displacements, axis=1).max()
    if max_displacement <= 0.0:
        return 1.0

    max_extent = max(np.ptp(nodes[:, 0]), np.ptp(nodes[:, 1]))
    return 0.15 * max_extent / max_displacement


def plot_deformed_mesh(
    nodes: np.ndarray,
    elements: np.ndarray,
    nodal_displacements: np.ndarray,
    output_path,
) -> Path:
    """Plot the undeformed and scaled deformed meshes together."""
    output_path = Path(output_path)
    ensure_dir(output_path.parent)

    scale = _deformation_scale(nodes, nodal_displacements)
    deformed_nodes = nodes + scale * nodal_displacements

    fig, ax = plt.subplots(figsize=(7, 3))
    ax.triplot(_triangulation(nodes, elements), color="0.75", linewidth=0.8, label="undeformed")
    ax.triplot(
        _triangulation(deformed_nodes, elements),
        color="tab:blue",
        linewidth=1.0,
        label="deformed",
    )
    ax.set_aspect("equal")
    ax.set_title(f"Undeformed vs. deformed mesh (scale={scale:.1f}x)")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(output_path, dpi=200)
    plt.close(fig)
    return output_path


def plot_displacement_magnitude(
    nodes: np.ndarray,
    elements: np.ndarray,
    nodal_displacements: np.ndarray,
    output_path,
) -> Path:
    """Plot the nodal displacement magnitude field."""
    output_path = Path(output_path)
    ensure_dir(output_path.parent)

    magnitude = np.linalg.norm(nodal_displacements, axis=1)
    triangulation = _triangulation(nodes, elements)

    fig, ax = plt.subplots(figsize=(7, 3))
    contour = ax.tripcolor(triangulation, magnitude, shading="gouraud", cmap="viridis")
    ax.triplot(triangulation, color="white", linewidth=0.2, alpha=0.5)
    ax.set_aspect("equal")
    ax.set_title("Displacement magnitude")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    fig.colorbar(contour, ax=ax, label="|u|")
    fig.tight_layout()
    fig.savefig(output_path, dpi=200)
    plt.close(fig)
    return output_path


def save_summary_json(summary: dict, output_path) -> Path:
    """Write summary data to JSON with stable formatting."""
    output_path = Path(output_path)
    ensure_dir(output_path.parent)
    output_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return output_path
