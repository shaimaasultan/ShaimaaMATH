"""Block Factor — trial division seeded with primes from repeating-block repunits.

Command-line companion to tools/block-factor.html: for a chosen period P,
every divisor of P builds a block-repunit R(k) = (base^k - 1)/(base - 1) at
block widths 1, 2, and 3; each R(k) is fully factored (bounded search) and
the resulting primes are collected into one candidate list. Factoring N then
means peeling that list first -- before ever falling back to ordinary
sequential trial division. A number with real periodic structure resolves
almost immediately; one with none just falls through to the ordinary
search, no worse off than plain trial division.
"""

import argparse
import time

HARD_CAP = 2_000_000
WIDTHS = (1, 2, 3)


def divisors_of(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def r_base(base, k):
    return (base ** k - 1) // (base - 1)


def prime_factors_bounded(n):
    factors = []
    remaining = n
    t = 2
    while t * t <= remaining and t <= HARD_CAP:
        if remaining % t == 0:
            factors.append(t)
            remaining //= t
        else:
            t += 1
    complete = t * t > remaining
    if complete and remaining > 1:
        factors.append(remaining)
    return factors, complete, (1 if complete else remaining)


def build_candidates(period):
    ks = [k for k in divisors_of(period) if k > 1]
    candidates = []
    sources = {}
    for width in WIDTHS:
        base = 10 ** width
        for k in ks:
            r = r_base(base, k)
            factors, _complete, _remainder = prime_factors_bounded(r)
            for p in factors:
                if p not in candidates:
                    candidates.append(p)
                sources.setdefault(p, []).append(f"W={width},k={k}")
    candidates.sort()
    return candidates, sources


def factor_smart(n, candidate_primes):
    remaining = n
    steps = []
    for p in candidate_primes:
        while remaining % p == 0:
            steps.append((p, "smart"))
            remaining //= p
    t = 2
    while t * t <= remaining and t <= HARD_CAP:
        if remaining % t == 0:
            steps.append((t, "sequential"))
            remaining //= t
        else:
            t += 1
    complete = t * t > remaining
    if complete and remaining > 1:
        steps.append((remaining, "sequential"))
    return steps, complete, (1 if complete else remaining)


def exponent_form(steps):
    if not steps:
        return "1 (no prime factors)"
    counts = []
    for p, _via in steps:
        if counts and counts[-1][0] == p:
            counts[-1][1] += 1
        else:
            counts.append([p, 1])
    return " x ".join(f"{p}^{e}" if e > 1 else str(p) for p, e in counts)


def main():
    parser = argparse.ArgumentParser(description="Factor N using primes seeded from repeating-block repunits.")
    parser.add_argument("n", type=int, nargs="?", help="number to factor (N >= 2)")
    parser.add_argument("-p", "--period", type=int, default=12, help="period used to build the candidate list (default 12)")
    parser.add_argument("-l", "--list-candidates", action="store_true", help="print the candidate prime list and exit")
    parser.add_argument("-q", "--quiet", action="store_true", help="only print the final factorization")
    args = parser.parse_args()
    if args.period < 2:
        parser.error("period must be >= 2")

    start = time.perf_counter()
    candidates, sources = build_candidates(args.period)
    build_elapsed = time.perf_counter() - start

    if args.list_candidates:
        print(f"candidate primes for period {args.period} ({len(candidates)} found in {build_elapsed:.4f}s):")
        for p in candidates:
            print(f"  {p:>15}  from {', '.join(sources[p])}")
        return

    if args.n is None:
        parser.error("N is required unless -l/--list-candidates is given")
    if args.n < 2:
        parser.error("N must be >= 2")

    t0 = time.perf_counter()
    steps, complete, remainder = factor_smart(args.n, candidates)
    factor_elapsed = time.perf_counter() - t0

    smart_count = sum(1 for _, via in steps if via == "smart")
    seq_count = sum(1 for _, via in steps if via == "sequential")

    if not args.quiet:
        for p, via in steps:
            print(f"{p} ({via})")
        print()

    print(f"{args.n} = {exponent_form(steps)}")
    print(f"via candidate list: {smart_count}, via sequential fallback: {seq_count}")
    print(f"candidate build: {build_elapsed:.4f}s, factor: {factor_elapsed:.4f}s")
    if not complete:
        print(f"search capped at {HARD_CAP} -- remaining {remainder} not fully confirmed prime")


if __name__ == "__main__":
    main()
