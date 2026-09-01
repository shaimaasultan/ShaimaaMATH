"""Factor Peel — trial division peeled one layer at a time.

Command-line companion to tools/factor-peel.html: same tooth-tiling test
(does T tile the current remaining number cleanly?), run to completion
instead of stopped at one T. The moment a T tiles, it's peeled off and
the same T is tried again before moving on, since a prime factor can
repeat (180 = 2x2x3x3x5, not just 2x3x5).
"""

import argparse
import math


def factor_peel_steps(n):
    steps = []
    remaining = n
    t = 2
    while t * t <= remaining:
        q, r = divmod(remaining, t)
        if r == 0:
            steps.append({"t": t, "before": remaining, "after": q, "q": q, "r": r, "found": True})
            remaining = q
        else:
            steps.append({"t": t, "before": remaining, "after": remaining, "q": q, "r": r, "found": False})
            t += 1
    if remaining > 1:
        steps.append({
            "t": None, "before": remaining, "after": remaining,
            "q": None, "r": None, "found": True, "prime_remainder": True,
        })
    return steps


def factorize(n):
    steps = factor_peel_steps(n)
    return [s["before"] if s.get("prime_remainder") else s["t"] for s in steps if s["found"]]


def exponent_form(factors):
    if not factors:
        return "1 (no prime factors)"
    counts = []
    for f in factors:
        if counts and counts[-1][0] == f:
            counts[-1][1] += 1
        else:
            counts.append([f, 1])
    parts = [f"{p}^{e}" if e > 1 else str(p) for p, e in counts]
    return " x ".join(parts)


def narrate(n, verbose=True):
    steps = factor_peel_steps(n)
    for s in steps:
        if s.get("prime_remainder"):
            next_t = math.isqrt(s["before"]) + 1
            line = (
                f"Remaining {s['before']} has no divisor <= sqrt({s['before']}) "
                f"(next T would be {next_t}, and {next_t}^2 > {s['before']}) -- so {s['before']} is prime."
            )
        elif s["found"]:
            line = (
                f"T={s['t']} against {s['before']} -> {s['before']} = {s['t']}x{s['q']} + 0, tiles cleanly. "
                f"Peel: {s['before']} -> {s['after']}."
            )
        else:
            line = (
                f"T={s['t']} against {s['before']} -> {s['before']} = {s['t']}x{s['q']} + {s['r']}, "
                f"leftover sliver of {s['r']}. Not a factor."
            )
        if verbose:
            print(line)

    factors = [s["before"] if s.get("prime_remainder") else s["t"] for s in steps if s["found"]]
    if verbose:
        print()
    print(f"{n} = {exponent_form(factors)}")
    return factors


def main():
    parser = argparse.ArgumentParser(description="Peel a number's prime factors one tooth-tiling test at a time.")
    parser.add_argument("n", type=int, help="number to factor (N >= 2)")
    parser.add_argument("-q", "--quiet", action="store_true", help="only print the final factorization")
    args = parser.parse_args()
    if args.n < 2:
        parser.error("N must be >= 2")
    narrate(args.n, verbose=not args.quiet)


if __name__ == "__main__":
    main()
