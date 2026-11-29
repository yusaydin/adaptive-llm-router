"""Offline routing benchmark on a labeled prompt set.

Reports how often each router picks the expected model tier and the estimated
relative cost compared with always using the largest model. This measures
routing decisions only; answer-quality evaluation (running the routed
configurations and judging the answers) is the next milestone.

Usage:
    python benchmarks/evaluate.py [path/to/prompts.jsonl]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from adaptive_router import FixedRouter, ModelCatalog, RuleBasedRouter  # noqa: E402


def load(path: Path):
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def evaluate(router, rows, catalog):
    hits = 0
    cost = 0.0
    for row in rows:
        decision = router.route(row["prompt"])
        hits += decision.config.tier == row["expected_tier"]
        cost += catalog.for_tier(decision.config.tier).relative_cost
    return hits / len(rows), cost


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "benchmarks" / "seed_prompts.jsonl"
    rows = load(path)
    catalog = ModelCatalog.claude_default()
    routers = [FixedRouter(catalog=catalog), RuleBasedRouter(catalog=catalog)]

    _, baseline_cost = evaluate(routers[0], rows, catalog)
    print(f"{len(rows)} prompts from {path.name}\n")
    print(f"{'router':<12} {'tier accuracy':>14} {'relative cost':>14}")
    for router in routers:
        acc, cost = evaluate(router, rows, catalog)
        print(f"{router.name:<12} {acc:>13.0%} {cost / baseline_cost:>13.0%}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
