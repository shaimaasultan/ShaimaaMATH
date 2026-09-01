"""Factor Peel — parallel, chunked trial division for one very large N.

Same peeling loop as factor_peel.py, but the search for the *next*
divisor is spread across worker processes instead of tested one T at a
time: the candidate range [low, sqrt(remaining)] is split into chunks,
each worker scans its own chunk, and the smallest hit across all chunks
wins. Once a factor is fully divided out, sqrt(remaining) is recomputed
against the smaller remaining value before the next parallel search --
the search range keeps shrinking with the number, exactly like the
sequential version, just parallelized per round. The lower bound also
only ever climbs (to the last factor found), so no chunk ever re-scans
divisors already ruled out.

Worth it only once sqrt(N) itself is large enough that splitting it
across cores beats the process-pool overhead -- for small N, python
factor_peel.py is faster.
"""

import argparse
import math
import os
import time
from concurrent.futures import ProcessPoolExecutor


def _scan_chunk(args):
    n, start, end = args
    for t in range(start, end + 1):
        if n % t == 0:
            return t
    return None


def _make_chunks(low, high, num_chunks):
    if low > high:
        return []
    span = high - low + 1
    num_chunks = max(1, min(num_chunks, span))
    chunk_size = math.ceil(span / num_chunks)
    chunks = []
    start = low
    while start <= high:
        end = min(start + chunk_size - 1, high)
        chunks.append((start, end))
        start = end + 1
    return chunks


def smallest_factor_parallel(n, low, executor, num_workers):
    bound = math.isqrt(n)
    if low > bound:
        return None
    chunks = _make_chunks(low, bound, num_workers)
    results = executor.map(_scan_chunk, [(n, a, b) for a, b in chunks])
    found = [r for r in results if r is not None]
    return min(found) if found else None


def factor_peel_parallel(n, executor, num_workers):
    factors = []
    remaining = n
    low = 2
    while True:
        d = smallest_factor_parallel(remaining, low, executor, num_workers)
        if d is None:
            if remaining > 1:
                factors.append(remaining)
            break
        while remaining % d == 0:
            factors.append(d)
            remaining //= d
        low = d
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
    parser = argparse.ArgumentParser(description="Factor one (large) N using a parallel, chunked divisor search.")
    parser.add_argument("n", type=int, help="number to factor (N >= 2)")
    parser.add_argument("-w", "--workers", type=int, default=None, help="worker processes (default: CPU count)")
    args = parser.parse_args()
    if args.n < 2:
        parser.error("N must be >= 2")
    num_workers = args.workers or os.cpu_count() or 1

    start_time = time.perf_counter()
    with ProcessPoolExecutor(max_workers=num_workers) as executor:
        factors = factor_peel_parallel(args.n, executor, num_workers)
    elapsed = time.perf_counter() - start_time

    print(f"{args.n} = {exponent_form(factors)}")
    print(f"elapsed: {elapsed:.4f}s (workers={num_workers})")


if __name__ == "__main__":
    main()
