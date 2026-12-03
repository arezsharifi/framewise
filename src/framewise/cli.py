"""Command-line interface for the page replacement simulator."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from .simulator import Policy, simulate


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser used by the command-line entry point."""
    parser = argparse.ArgumentParser(
        description="Inspect FIFO or LRU page replacement one reference at a time."
    )
    parser.add_argument(
        "references", metavar="PAGE", type=int, nargs="+",
        help="page identifiers in reference order",
    )
    parser.add_argument(
        "--capacity", type=int, required=True,
        help="positive number of available frames",
    )
    parser.add_argument(
        "--policy", choices=[policy.value for policy in Policy], required=True,
        help="replacement policy",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the simulator and print a readable event table."""
    args = build_parser().parse_args(argv)
    try:
        result = simulate(args.references, args.capacity, args.policy)
    except ValueError as exc:
        build_parser().error(str(exc))

    print("Step  Page  Result  Frames  Evicted")
    for event in result.events:
        outcome = "hit" if event.hit else "miss"
        frames = ", ".join(str(page) for page in event.frames)
        evicted = "-" if event.evicted is None else str(event.evicted)
        print(f"{event.step:>4}  {str(event.page):>4}  {outcome:>6}  [{frames}]  {evicted}")

    print(
        f"\n{result.policy.value}: {result.hits} hits, {result.misses} misses, "
        f"hit rate {result.hit_rate:.1%}"
    )
    return 0