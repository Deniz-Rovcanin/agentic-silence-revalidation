"""Independent check of Table 8 and a proposed extension, using Python 3.10+.

Run python3 lru_review_v7.py for k=2 and k=3.
Run python3 lru_review_v7.py --k4 to include 10 million further cases.
No files, network, model weights or third-party libraries are required.
The inputs are synthetic key traces and binary demand masks, never model logs.
The k=3, k=4 and classification checks were added in this review.
"""

import argparse
from collections import Counter
from itertools import product
from math import factorial


def calls(keys, demand, capacity, touch_skipped_hits):
    """Count calls from a cold, fully associative LRU, newest entry first."""
    cache = []
    count = 0
    for key, needed in zip(keys, demand, strict=True):
        if not needed and not touch_skipped_hits:
            continue
        if key in cache:
            cache.remove(key)
        elif not needed:
            continue
        else:
            count += 1
        cache.insert(0, key)
        if len(cache) > capacity:
            cache.pop()
    return count


def minimal_form(keys, demand, k):
    """Proposed classification at length k+3 with k+1 available keys."""
    if len(keys) != k + 3 or keys[0] != keys[-1] or demand.count(0) != 1:
        return False
    skip = demand.index(0)
    if not 2 <= skip <= k or keys[skip] != keys[0]:
        return False
    others = keys[1:skip] + keys[skip+1:-1]
    return len(set(others)) == k and keys[0] not in others


def sign(value):
    return (value > 0) - (value < 0)


def summarize(counts):
    return tuple(counts[delta] for delta in (-1, 0, 1))


def enumerate_grid(k):
    length = k + 3
    all_needed = (1,) * length
    masks = list(product((0, 1), repeat=length))
    deferred, refreshed, difference = Counter(), Counter(), Counter()
    for keys in product(range(k + 1), repeat=length):
        eager = calls(keys, all_needed, k, False)
        for demand in masks:
            plain = calls(keys, demand, k, False)
            touch = calls(keys, demand, k, True)
            if (plain > eager) != minimal_form(keys, demand, k):
                raise AssertionError(('unexpected pattern', keys, demand))
            if touch > eager:
                raise AssertionError(('counterexample', keys, demand))
            deferred[sign(plain - eager)] += 1
            refreshed[sign(touch - eager)] += 1
            difference[sign(touch - plain)] += 1
    expected = factorial(k + 1) * (k - 1)
    if deferred[1] != expected:
        raise AssertionError((deferred[1], expected))
    if k == 2 and (summarize(deferred), summarize(refreshed)) != (
            (5031, 2739, 6), (5025, 2751, 0)):
        raise AssertionError('Table 8 mismatch')
    print(f'k={k}, length={length}, cases={sum(deferred.values()):,}')
    print('  Fewer / equal / more calls')
    print('  Defer vs eager  ', summarize(deferred))
    print('  Refresh vs eager', summarize(refreshed))
    print('  Refresh vs defer', summarize(difference))
    print('  Reversals matching the proposed formula:', expected)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--k4', action='store_true', help='also run k=4')
    args = parser.parse_args()
    for capacity in range(2, 5 if args.k4 else 4):
        enumerate_grid(capacity)
