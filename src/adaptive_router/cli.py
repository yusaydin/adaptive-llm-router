"""Command line: ``adaptive-router "your prompt"`` prints the routing decision."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from .strategies import FixedRouter, RuleBasedRouter


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="adaptive-router", description=__doc__)
    parser.add_argument("prompt", nargs="?", help="prompt to route (reads stdin if omitted)")
    parser.add_argument("--strategy", choices=["rule_based", "fixed"], default="rule_based")
    args = parser.parse_args(argv)

    prompt = args.prompt if args.prompt is not None else sys.stdin.read()
    router = RuleBasedRouter() if args.strategy == "rule_based" else FixedRouter()
    print(json.dumps(router.route(prompt).as_dict(), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
