"""Factor Peel — streamed one factor at a time, for very large N.

factor_peel.py builds the whole list of trial-division steps before
returning anything. For a large prime, that list can run into the
millions before you see a single result. This version is a generator:
each step is produced and yielded the moment it's found, so the caller
can react immediately -- print progress, stop early, whatever -- without
ever holding more than one step in memory.

Same recomputed-sqrt-each-round shrinking as the other versions: the
loop bound is t*t <= remaining, and remaining only ever shrinks as
factors get peeled off, so the candidate range keeps tightening on its
own as the generator runs.
"""

import argparse
import time


def factor_peel_stream(n):
    remaining = n
    t = 2
    while t * t <= remaining:
        q, r = divmod(remaining, t)
        if r == 0:
            yield {"t": t, "before": remaining, "after": q, "q": q, "r": r, "found": True}
            remaining = q
        else:
            yield {"t": t, "before": remaining, "after": remaining, "q": q, "r": r, "found": False}
            t += 1
    if remaining > 1:
        yield {
            "t": None, "before": remaining, "after": remaining,
            "q": None, "r": None, "found": True, "prime_remainder": True,
        }


def factorize_stream(n):
    for step in factor_peel_stream(n):
        if step["found"]:
            yield step["before"] if step.get("prime_remainder") else step["t"]


def main():
    parser = argparse.ArgumentParser(description="Stream a number's prime factors one at a time as they're found.")
    parser.add_argument("n", type=int, help="number to factor (N >= 2)")
    parser.add_argument("-v", "--verbose", action="store_true", help="also print every miss, not just found factors")
    args = parser.parse_args()
    if args.n < 2:
        parser.error("N must be >= 2")

    start_time = time.perf_counter()
    factors = []
    for step in factor_peel_stream(args.n):
        elapsed = time.perf_counter() - start_time
        if step.get("prime_remainder"):
            print(f"[{elapsed:8.4f}s] {step['before']} is prime -- last factor")
            factors.append(step["before"])
        elif step["found"]:
            print(f"[{elapsed:8.4f}s] found factor {step['t']}  ({step['before']} -> {step['after']})")
            factors.append(step["t"])
        elif args.verbose:
            print(f"[{elapsed:8.4f}s] T={step['t']} misses {step['before']} (remainder {step['r']})")

    total = time.perf_counter() - start_time
    parts = []
    counts = []
    for f in factors:
        if counts and counts[-1][0] == f:
            counts[-1][1] += 1
        else:
            counts.append([f, 1])
    parts = [f"{p}^{e}" if e > 1 else str(p) for p, e in counts]
    print(f"{args.n} = {' x '.join(parts) if parts else '1 (no prime factors)'}")
    print(f"elapsed: {total:.4f}s")


if __name__ == "__main__":
    main()
