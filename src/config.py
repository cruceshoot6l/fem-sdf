from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class MaterialConfig:
    E: float = 1_000.0
    nu: float = 0.30
    thickness: float = 1.0
    model: str = "plane_stress"


@dataclass(frozen=True)
class DomainConfig:
    Lx: float = 1.0
    Ly: float = 0.4


@dataclass(frozen=True)
class MeshConfig:
    nx: int = 16
    ny: int = 8
    element_type: str = "CST"


@dataclass(frozen=True)
class LoadingConfig:
    mode: str = "right_edge_x_displacement"
    prescribed_displacement: float = 0.01


@dataclass(frozen=True)
class ProjectConfig:
    project_name: str = "paper1_dual_sdf_contact"
    version: str = "0.1.0"
    stage: str = "step2_bulk_demo"
    description: str = (
        "Minimal scaffold with a 2D bulk elasticity demo for the first "
        "frictionless dual-SDF contact paper."
    )
    material: MaterialConfig = field(default_factory=MaterialConfig)
    domain: DomainConfig = field(default_factory=DomainConfig)
    mesh: MeshConfig = field(default_factory=MeshConfig)
    loading: LoadingConfig = field(default_factory=LoadingConfig)
    output_dir: str = "data/results/step2_2d_bulk"

    def to_dict(self) -> dict:
        return asdict(self)


def get_config() -> ProjectConfig:
    return ProjectConfig()
