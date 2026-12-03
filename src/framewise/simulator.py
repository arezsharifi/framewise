"""Step-by-step FIFO and LRU page replacement simulation."""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
from enum import Enum
from typing import Hashable, Iterable


class Policy(str, Enum):
    """Supported page replacement policies."""

    FIFO = "FIFO"
    LRU = "LRU"


@dataclass(frozen=True, slots=True)
class PageEvent:
    """The result of processing one page reference.

    ``frames`` follows the policy's ordering: oldest resident first for FIFO,
    and least recently used first for LRU.
    """

    step: int
    page: Hashable
    hit: bool
    frames: tuple[Hashable, ...]
    evicted: Hashable | None = None


@dataclass(frozen=True, slots=True)
class SimulationResult:
    """Immutable summary and event history for one simulation."""

    policy: Policy
    capacity: int
    events: tuple[PageEvent, ...]

    @property
    def hits(self) -> int:
        """Return the number of references already resident in a frame."""
        return sum(event.hit for event in self.events)

    @property
    def misses(self) -> int:
        """Return the number of references not already resident in a frame."""
        return len(self.events) - self.hits

    @property
    def hit_rate(self) -> float:
        """Return the fraction of references that were hits, or zero if empty."""
        if not self.events:
            return 0.0
        return self.hits / len(self.events)


def simulate(
    references: Iterable[Hashable], capacity: int, policy: Policy | str
) -> SimulationResult:
    """Simulate page references under FIFO or LRU.

    Args:
        references: An iterable of hashable page identifiers.
        capacity: The positive number of available frames.
        policy: A ``Policy`` member or its string value (``"FIFO"`` or ``"LRU"``).

    Raises:
        ValueError: If capacity is not a positive integer or policy is unknown.
        TypeError: If a page reference is unhashable.
    """
    if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
        raise ValueError("capacity must be a positive integer")

    try:
        selected_policy = Policy(policy)
    except (ValueError, TypeError) as exc:
        raise ValueError("policy must be 'FIFO' or 'LRU'") from exc

    # Insertion order represents FIFO age. For LRU, hits move pages to the end.
    resident: OrderedDict[Hashable, None] = OrderedDict()
    events: list[PageEvent] = []

    for step, page in enumerate(references, start=1):
        if page in resident:
            if selected_policy is Policy.LRU:
                resident.move_to_end(page)
            events.append(PageEvent(step, page, True, tuple(resident)))
            continue

        evicted: Hashable | None = None
        if len(resident) == capacity:
            evicted, _ = resident.popitem(last=False)
        resident[page] = None
        events.append(PageEvent(step, page, False, tuple(resident), evicted))

    return SimulationResult(selected_policy, capacity, tuple(events))