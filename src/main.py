import argparse

from .config import get_config


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="paper1_dual_sdf_contact CLI")
    parser.add_argument(
        "--run-step2",
        action="store_true",
        help="Run the STEP2 2D bulk elasticity demo.",
    )
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    config = get_config()
    print(f"Project: {config.project_name}")
    print(f"Version: {config.version}")
    print(f"Stage: {config.stage}")

    if args.run_step2:
        from .experiments import run_step2_2d_bulk_demo

        summary = run_step2_2d_bulk_demo(config.output_dir)
        print(f"Case: {summary['case_name']}")
        print(f"Nodes: {summary['num_nodes']}")
        print(f"Elements: {summary['num_elements']}")
        print(f"Max displacement: {summary['max_displacement']:.6e}")
        print(f"Mean displacement: {summary['mean_displacement']:.6e}")
        print(f"Strain energy: {summary['strain_energy']:.6e}")
        return 0

    print("Bootstrap complete: step1 skeleton is ready.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
