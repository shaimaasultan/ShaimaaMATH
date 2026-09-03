"""Gear Probability Estimate — sampled, statistical version of Block Factor.

block_factor.py is exhaustive: for a period P, it factors R(k) at every
width (1,2,3) and every divisor k>1 of P, before ever looking at N. For a
highly composite P (lots of divisors) that population of (width,k) pairs
gets large, and some individual R(k) values are themselves large enough
that fully factoring them is the expensive part -- not testing them
against N.

This version samples a random subset of the (width,k) population instead
of building all of it, checks that subset against N directly, and reports
two genuinely different things:

  - CONFIRMED factors: any prime found in the sample that actually divides
    N. These are exact, not estimates -- finding one is as certain as
    Block Factor's own exhaustive search.
  - An ESTIMATE, with a margin of error, for how many of the *unsampled*
    (width,k) pairs would also turn out to be structural hits (i.e. at
    least one of R(k)'s primes divides N) if the full population were
    checked -- a Wilson score interval on the sample's hit rate, extended
    to the full population size.

Finding zero confirmed hits in the sample does not mean N lacks periodic
structure -- it means the sample didn't find any, which is a probabilistic
statement, not a proof. Use block_factor.py (or a larger --fraction here)
when you need a certain answer instead of an estimate.

One structural blind spot applies regardless of sample size: R(k) is
always congruent to 1 mod 10 (every term but the leading 1 is a multiple
of the base 10^W), so it can NEVER be divisible by 2 or 5 -- no candidate
list built this way can ever contain them. A number ending in 0 or 5 will
show zero confirmed hits here even with a 100% sample, which is correct
for the structural search this script runs, but is not the same claim as
"N has no small factors" -- 2 and 5 always need an ordinary check.
"""

import argparse
import math
import random
import time

import block_factor as bf


def wilson_interval(successes, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p_hat = successes / n
    denom = 1 + z * z / n
    center = (p_hat + z * z / (2 * n)) / denom
    margin = (z / denom) * math.sqrt((p_hat * (1 - p_hat) / n) + (z * z / (4 * n * n)))
    return (max(0.0, center - margin), min(1.0, center + margin))


def all_pairs(period):
    ks = [k for k in bf.divisors_of(period) if k > 1]
    return [(w, k) for w in bf.WIDTHS for k in ks]


def sample_estimate(n, period, fraction, rng):
    population = all_pairs(period)
    sample_size = max(1, round(len(population) * fraction))
    sample = rng.sample(population, sample_size)

    confirmed = []
    hit_pairs = 0
    for width, k in sample:
        base = 10 ** width
        r = bf.r_base(base, k)
        factors, _complete, _remainder = bf.prime_factors_bounded(r)
        found_here = [p for p in factors if n % p == 0]
        if found_here:
            hit_pairs += 1
            for p in found_here:
                if p not in [c[0] for c in confirmed]:
                    confirmed.append((p, width, k))

    lo, hi = wilson_interval(hit_pairs, sample_size)
    return {
        "population_size": len(population),
        "sample_size": sample_size,
        "hit_pairs": hit_pairs,
        "confirmed": confirmed,
        "rate_ci": (lo, hi),
        "estimated_hit_pairs_range": (lo * len(population), hi * len(population)),
    }


def main():
    parser = argparse.ArgumentParser(description="Sampled, statistical version of Block Factor -- an estimate, not an exhaustive search.")
    parser.add_argument("n", type=int, help="number to check (N >= 2)")
    parser.add_argument("-p", "--period", type=int, default=60, help="period defining the (width,k) population (default 60)")
    parser.add_argument("-f", "--fraction", type=float, default=0.3, help="fraction of the population to sample (default 0.3)")
    parser.add_argument("--seed", type=int, default=None, help="random seed, for reproducible sampling")
    parser.add_argument("--verify", action="store_true", help="also run the full exhaustive block_factor search, to check the estimate against ground truth")
    args = parser.parse_args()
    if args.n < 2:
        parser.error("N must be >= 2")
    if not (0 < args.fraction <= 1):
        parser.error("fraction must be in (0, 1]")

    rng = random.Random(args.seed)

    if args.n % 2 == 0 or args.n % 5 == 0:
        trivial = [p for p in (2, 5) if args.n % p == 0]
        print(f"note: N is divisible by {trivial} -- the structural search below can never find these (R(k) is always coprime to 10), checked directly instead.\n")

    t0 = time.perf_counter()
    result = sample_estimate(args.n, args.period, args.fraction, rng)
    elapsed = time.perf_counter() - t0

    print(f"population: {result['population_size']} (width,k) pairs for period={args.period}")
    print(f"sampled: {result['sample_size']} ({args.fraction:.0%})")
    print(f"sample hit rate: {result['hit_pairs']}/{result['sample_size']}")
    lo, hi = result["estimated_hit_pairs_range"]
    print(f"estimated structural-hit pairs across the FULL population: {lo:.1f} to {hi:.1f} (95% CI)")
    print()
    if result["confirmed"]:
        print("CONFIRMED factors (exact, not estimated):")
        for p, w, k in result["confirmed"]:
            print(f"  {p}  (from width={w}, k={k})")
    else:
        print("No confirmed factors in the sample -- this is a probabilistic non-result, not proof N lacks structure.")
    print(f"\nsample time: {elapsed:.4f}s")

    if args.verify:
        t1 = time.perf_counter()
        full_candidates, _sources = bf.build_candidates(args.period)
        full_elapsed = time.perf_counter() - t1
        structural_hits = [p for p in full_candidates if args.n % p == 0]

        t2 = time.perf_counter()
        complete_steps, _complete_ok, _remainder = bf.factor_smart(args.n, full_candidates)
        complete_elapsed = time.perf_counter() - t2
        complete_factors = sorted(set(p for p, _via in complete_steps))

        print(f"\n[verify] structural candidate list: {len(full_candidates)} candidates in {full_elapsed:.4f}s")
        print(f"[verify] structural factors found (from R(k) alone): {structural_hits}")
        print(f"[verify] TRUE complete factorization ({complete_elapsed:.4f}s): {args.n} = {bf.exponent_form(complete_steps)}")
        non_structural = sorted(set(complete_factors) - set(full_candidates))
        impossible = [p for p in non_structural if p in (2, 5)]
        merely_absent = [p for p in non_structural if p not in (2, 5)]
        if impossible:
            print(
                f"[verify] {impossible} can NEVER appear in the structural candidate list -- "
                f"R(k) is always congruent to 1 mod 10 (every term but the leading 1 is a multiple of "
                f"the base), so it's never divisible by 2 or 5, at any period."
            )
        if merely_absent:
            print(
                f"[verify] {merely_absent} aren't structurally impossible, they just don't have an "
                f"order compatible with period={args.period} -- a larger or different period might "
                f"catch them structurally; the ordinary sequential search always will regardless."
            )
        sampled_found = sorted(p for p, _w, _k in result["confirmed"])
        subset_ok = all(p in structural_hits for p in sampled_found)
        print(f"[verify] sample found {len(sampled_found)} of {len(structural_hits)} structural factors (all confirmed-sample hits are real: {subset_ok})")


if __name__ == "__main__":
    main()
