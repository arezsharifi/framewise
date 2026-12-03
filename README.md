# Framewise

Framewise is a small, dependency-free command-line tool for exploring page replacement. Give it a sequence of page references and a frame capacity, then inspect hits, misses, and the resident pages after every step.

## Requirements

- Python 3.11 or newer
- No third-party runtime dependencies

## Run

From the project root, set `PYTHONPATH=src` so Python can find the package:

```text
PYTHONPATH=src python -m framewise --capacity 3 --policy LRU 1 2 3 1 4 1 2 5
```

Choose `FIFO` or `LRU` for `--policy`. The displayed frame order is oldest to newest for FIFO and least recently used to most recently used for LRU.

To run the tests:

```text
python -m unittest discover -s tests
```

## Python API

```python
from framewise import Policy, simulate

result = simulate([1, 2, 1, 3, 1], capacity=2, policy=Policy.LRU)
print(result.hits, result.misses, result.hit_rate)
for event in result.events:
    print(event.step, event.page, event.hit, event.frames)
```

`simulate` accepts any iterable of hashable page identifiers, including generators. The returned result contains an immutable event history. Steps are numbered starting at one; an empty reference sequence has a hit rate of `0.0`.

## What to observe

- **FIFO** evicts the page that has been resident the longest. A hit does not change its queue position.
- **LRU** evicts the page that has gone unused for the longest time. A hit makes that page the most recently used.
- Both policies use a hash table-backed ordered collection, giving average constant-time lookup and updates per reference. Recording all events takes space proportional to the input length.

The simulator models page references and frame occupancy only. It does not model disk I/O, dirty pages, or operating-system scheduling.