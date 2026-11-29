import argparse
import json
from pathlib import Path

from .audit import audit


def main():
    parser = argparse.ArgumentParser(description="Research declaration audit and optional native DEV comparison.")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("audit")
    check.add_argument("packet", type=Path)
    compare = sub.add_parser("forge-compare", help="Native classification/group-mean regression DEV comparison; logs dataset access.")
    compare.add_argument("--project-root", type=Path, required=True)
    compare.add_argument("--forge-root", type=Path, required=True)
    compare.add_argument("--baseline", required=True, help="Project-relative Run JSON")
    compare.add_argument("--candidate", required=True, help="Project-relative Run JSON")
    compare.add_argument("--metric", choices=["macro_F1", "balanced_accuracy", "MAE", "RMSE"], required=True)
    compare.add_argument("--iterations", type=int, default=300)
    args = parser.parse_args()
    try:
        if args.command == "audit":
            packet = json.loads(args.packet.read_text(encoding="utf-8"))
            result = audit(packet)
        else:
            from .forge import compare_dev_runs
            result = compare_dev_runs(args.project_root, args.forge_root, args.baseline,
                                      args.candidate, args.metric, iterations=args.iterations)
    except (OSError, ValueError, ImportError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    return 1 if result.get("issues") else 0


if __name__ == "__main__":
    raise SystemExit(main())
