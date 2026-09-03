"""Gear Rank — order trial divisors by digit-weight hit probability.

Combines block_factor.py's structural candidate list (primes guaranteed
by repeating-block structure) with digit-weight reasoning about the
*rest* of the search space: for a number with L digits, each digit is
0-9 independently, so N mod T is a sum of independent terms
d_i * (10^i mod T) -- and that sum's distribution over Z/TZ can be
computed exactly (no sampling) by convolving each digit's contribution
in turn, giving an exact P(N mod T == 0) under a "digits are unknown"
model. That deviates from the naive 1/T for small T or L -- verified
against direct enumeration.

The honest result of testing this as an ordering heuristic: it never
actually reorders anything. 1/T already strictly decreases in T, and
the digit-weight deviation is always smaller than the gap between 1/T
and 1/(T+1) -- verified for L=1..5 against plain ascending order, exact
match every time, and the deviation itself decays geometrically with L
(roughly 10x per extra digit), vanishing below floating-point precision
by around 8-9 digits. So probability-by-digit-weight alone can't beat
"try small numbers first" -- it doesn't know anything trial division's
own ascending order didn't already assume. This module keeps the exact
probability machinery (it's real, and useful for seeing *why* the null
result holds) but the CLI says plainly when ranking changed nothing,
rather than pretending a reorder happened.
"""

import argparse
import math
import time

import block_factor as bf

RANK_CAP = 300


def weight_seq(t, length):
    weights = []
    cur = 1 % t
    for _ in range(length):
        weights.append(cur)
        cur = (cur * 10) % t
    return weights


def prob_zero(t, length):
    """Exact P(N mod t == 0) for `length` independent uniform digits 0-9."""
    weights = weight_seq(t, length)
    dist = [0.0] * t
    dist[0] = 1.0
    for w in weights:
        nxt = [0.0] * t
        for r, mass in enumerate(dist):
            if mass == 0.0:
                continue
            share = mass / 10.0
            for d in range(10):
                nxt[(r + d * w) % t] += share
        dist = nxt
    return dist[0]


def rank_candidates(length, lo, hi):
    scored = [(prob_zero(t, length), t) for t in range(lo, hi + 1)]
    scored.sort(key=lambda pair: (-pair[0], pair[1]))
    return [t for _p, t in scored]


def ranking_changed_order(length, lo, hi):
    """True iff probability-ranking actually differs from plain ascending order."""
    return rank_candidates(length, lo, hi) != list(range(lo, hi + 1))


def factor_ranked(n, block_candidates, rank_cap=RANK_CAP):
    remaining = n
    steps = []

    for p in block_candidates:
        while remaining % p == 0:
            steps.append((p, "block"))
            remaining //= p

    length = len(str(n))
    bound = min(math.isqrt(remaining), rank_cap)
    if bound >= 2:
        for t in rank_candidates(length, 2, bound):
            if t * t > remaining:
                continue
            while remaining % t == 0:
                steps.append((t, "ranked"))
                remaining //= t

    t = rank_cap + 1
    while t * t <= remaining and t <= bf.HARD_CAP:
        if remaining % t == 0:
            steps.append((t, "sequential"))
            remaining //= t
        else:
            t += 1
    complete = t * t > remaining
    if complete and remaining > 1:
        steps.append((remaining, "sequential"))
    return steps, complete, (1 if complete else remaining)


def main():
    parser = argparse.ArgumentParser(description="Factor N, trying likely divisors (by digit-weight probability) before unlikely ones.")
    parser.add_argument("n", type=int, help="number to factor (N >= 2)")
    parser.add_argument("-p", "--period", type=int, default=12, help="period for the block-factor candidate list (default 12)")
    parser.add_argument("-q", "--quiet", action="store_true", help="only print the final factorization")
    parser.add_argument("--compare", action="store_true", help="also time plain block_factor.py's ascending order for comparison")
    args = parser.parse_args()
    if args.n < 2:
        parser.error("N must be >= 2")

    t0 = time.perf_counter()
    candidates, _sources = bf.build_candidates(args.period)
    t1 = time.perf_counter()
    steps, complete, remainder = factor_ranked(args.n, candidates)
    t2 = time.perf_counter()
    length = len(str(args.n))
    changed = ranking_changed_order(length, 2, min(math.isqrt(args.n), RANK_CAP))
    t3 = time.perf_counter()

    if not args.quiet:
        for p, via in steps:
            print(f"{p} ({via})")
        print()

    print(f"{args.n} = {bf.exponent_form(steps)}")
    by_via = {}
    for _p, via in steps:
        by_via[via] = by_via.get(via, 0) + 1
    print("via: " + ", ".join(f"{k}={v}" for k, v in by_via.items()))
    print(f"candidate build: {t1 - t0:.4f}s, ranked factor: {t2 - t1:.4f}s, ranking check: {t3 - t2:.4f}s")
    print(
        f"probability ranking {'DID' if changed else 'did NOT'} change the search order vs plain ascending "
        f"(for N with {length} digits, 1/T dominates any digit-weight deviation)"
    )
    if not complete:
        print(f"search capped -- remaining {remainder} not fully confirmed prime")

    if args.compare:
        t3 = time.perf_counter()
        plain_steps, _c, _r = bf.factor_smart(args.n, candidates)
        t4 = time.perf_counter()
        print(f"\n[compare] plain ascending order: {t4 - t3:.4f}s, {len(plain_steps)} factors")
        print(f"[compare] ranked order:          {t2 - t1:.4f}s, {len(steps)} factors")


if __name__ == "__main__":
    main()
