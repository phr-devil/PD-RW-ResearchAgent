import argparse
import json
from pathlib import Path

from .audit import audit


def main():
    parser = argparse.ArgumentParser(description="Audit a transient research declaration packet.")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("audit")
    check.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        packet = json.loads(args.packet.read_text(encoding="utf-8"))
        result = audit(packet)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    return 0 if not result["issues"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
