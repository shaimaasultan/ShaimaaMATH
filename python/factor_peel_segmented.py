"""Factor Peel — segmented sieve, factor a whole range [M, N] at once.

Extends factor_peel.py the way tools/interval-combs.html extends
tools/sawtooth-sieve.html: instead of one number anchored at 0, work over
an arbitrary window [M, N]. Primes up to sqrt(N) are computed exactly
once (a small sieve), then each prime is walked across the *whole*
segment -- starting at the first multiple of p at or after M, using the
same First(M, T) = M + ((T - (M mod T)) % T) formula from Interval Combs
-- dividing it out of every number in the window that it hits. Whatever
is left of a number after every prime <= sqrt(N) has been tried is
either 1 or a single prime larger than sqrt(N).

This is the same trick that makes the Sieve of Eratosthenes fast: instead
of sqrt(n) trial divisions per number (factor_peel.py's approach, repeated
once per number in the range), each prime does one sweep over the whole
segment. For a segment of R numbers, that's O(R log log sqrt(N)) total
instead of O(R * sqrt(N) / ln sqrt(N)).
"""

import argparse
import math
import time


def sieve_primes(limit):
    if limit < 2:
        return []
    is_prime = bytearray([1]) * (limit + 1)
    is_prime[0] = is_prime[1] = 0
    for i in range(2, math.isqrt(limit) + 1):
        if is_prime[i]:
            span = len(range(i * i, limit + 1, i))
            is_prime[i * i :: i] = bytearray(span)
    return [i for i, flag in enumerate(is_prime) if flag]


def first_multiple_at_or_after(m, t):
    return m + ((t - (m % t)) % t)


def segmented_factorize(lo, hi):
    if lo < 1:
        raise ValueError("lo must be >= 1 (0 has no prime factorization)")
    size = hi - lo + 1
    remaining = list(range(lo, hi + 1))
    factors = [[] for _ in range(size)]

    limit = math.isqrt(hi)
    for p in sieve_primes(limit):
        m = first_multiple_at_or_after(lo, p)
        while m <= hi:
            idx = m - lo
            while remaining[idx] % p == 0:
                factors[idx].append(p)
                remaining[idx] //= p
            m += p

    for i in range(size):
        if remaining[i] > 1:
            factors[i].append(remaining[i])

    return factors


def exponent_form(factors):
    if not factors:
        return "1 (no prime factors)"
    counts = []
    for f in factors:
        if counts and counts[-1][0] == f:
            counts[-1][1] += 1
        else:
            counts.append([f, 1])
    return " x ".join(f"{p}^{e}" if e > 1 else str(p) for p, e in counts)


def main():
    parser = argparse.ArgumentParser(description="Factor every number in [M, N] using a segmented sieve.")
    parser.add_argument("lo", type=int, help="range start M (>= 1)")
    parser.add_argument("hi", type=int, help="range end N (>= M)")
    parser.add_argument("-q", "--quiet", action="store_true", help="only print the elapsed time and count")
    args = parser.parse_args()
    if args.lo < 1 or args.hi < args.lo:
        parser.error("require 1 <= lo <= hi")

    start_time = time.perf_counter()
    factors = segmented_factorize(args.lo, args.hi)
    elapsed = time.perf_counter() - start_time

    if not args.quiet:
        for n, f in zip(range(args.lo, args.hi + 1), factors):
            print(f"{n} = {exponent_form(f)}")

    print(f"factored {args.hi - args.lo + 1} numbers in [{args.lo}, {args.hi}]")
    print(f"elapsed: {elapsed:.4f}s")


if __name__ == "__main__":
    main()
