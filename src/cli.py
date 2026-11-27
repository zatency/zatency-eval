import argparse
import sys

from .evaluator import ReleaseGateEvaluator


def main() -> int:
    parser = argparse.ArgumentParser(description="Zatency Eval CI/CD Release Gate CLI")
    parser.add_argument(
        "--exit-on-fail",
        action="store_true",
        help="Exit with code 1 if quality or security thresholds fail",
    )
    args = parser.parse_args()

    evaluator = ReleaseGateEvaluator()
    report = evaluator.run_sandbox_benchmark()
    print(report.model_dump_json(indent=2))

    if args.exit_on_fail and not report.gate_passed:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
