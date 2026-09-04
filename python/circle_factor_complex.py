"""Circle Factor (complex) — cmath port of circle_factor.py.

w(T) = e^((pi/i)*T - ln T), with T = target/N, built directly on Python's
native complex arithmetic (cmath.exp) instead of the hand-expanded sin/cos
identity. (pi/i)*T = -i*pi*T, so w(T) = (1/T)*(cos(pi*T) - i*sin(pi*T)):
Im(w(T)) == 0 exactly when T = target/N is a whole number, i.e. N divides
target.

Same fix as circle_factor.py's x_reduced_exact: the rotation e^{-i*pi*T}
has period 2 in T, so it only ever needs T mod 2 -- computed exactly via
target % (2*N) (arbitrary-precision int arithmetic) before any float
appears. Only ln(T) needs the actual magnitude of T, and log tolerates
the float's rounding fine (its derivative is 1/T, so a tiny absolute
error in a huge T stays a tiny *relative* error in ln T -- nothing like
the sin/cos blowup that motivated this fix in the first place).
"""

import argparse
import cmath
import math
import time

IMAG_TOL = 1e-9


def T_reduced_exact(n, target):
    """(target/n) mod 2, computed exactly before any float division happens."""
    s = target % (2 * n)  # exact -- arbitrary-precision int arithmetic
    return s / n           # s < 2n, so this quotient lands safely in [0, 2)


def w(n, target):
    """w(target/N) via a single complex exponential: (real, imaginary)."""
    T_reduced = T_reduced_exact(n, target)  # exact -- drives the rotation
    T_full = target / n                      # cosmetic magnitude only, feeds ln T
    exponent = (cmath.pi / 1j) * T_reduced - cmath.log(T_full)
    z = cmath.exp(exponent)
    return z.real, z.imag


def is_factor(n, target):
    """Im(w) == 0, checked relative to |w| -- not against a fixed tolerance.

    |w| = 1/T shrinks toward 0 for every candidate once target is huge, true
    factor or not, so comparing Im(w) to a flat tolerance would flag almost
    everything. Comparing it to a tolerance scaled by |w| itself asks the
    real question instead: is w's *angle* on the real axis, regardless of
    how small its radius is.
    """
    re, im = w(n, target)
    magnitude = math.hypot(re, im)
    return magnitude > 0 and abs(im) < IMAG_TOL * magnitude


def find_one_factor(remaining, start_bound=10000):
    """Smallest factor of remaining (>=2), or None if remaining is prime.

    2 is checked once, directly (remaining % 2), rather than through the
    circle test -- then the scan only needs odd candidates: any remaining
    even factor would already have been caught by this check or by peeling
    prior even factors, so no odd-only loop can find a genuinely new even
    factor of an already-2-free number.

    From n=3, the bound starts cheap (10000) and, if nothing turns up,
    multiplies by 10000 and resumes scanning where it left off -- so an
    easy target (small factor) resolves in one short pass, while a hard
    one (large smallest-factor, or genuinely prime) still gets the bound
    it actually needs. The scan never stops before bound reaches
    isqrt(remaining): reaching that is what proves remaining prime,
    rather than just assuming whatever's left over must be.
    """
    if remaining % 2 == 0:
        return 2

    true_bound = math.isqrt(remaining)
    bound = min(start_bound, true_bound)
    n = 1
    while True:
        while n < bound:
            n += 2
            if is_factor(n, remaining):
                return n
        if bound >= true_bound:
            return None  # scanned all the way to sqrt(remaining): remaining is prime
        bound = min(bound * 10000, true_bound)


def find_divisors(target):
    """Prime-factorize target via the circle test, then build every divisor
    from that factorization.

    Each factor is found by find_one_factor's escalating bound rather than
    a single flat isqrt(target) scan -- for this session's running example
    that would mean testing up to 1.3 billion candidates up front; peeling
    finds 3, 29, 67 almost immediately, leaving only the last, genuinely
    prime factor's own sqrt bound (~17.2 million) as real work. Composite
    divisors like 87 or 5829 never need their own scan -- they fall out of
    the factorization combinatorially once the primes are known.
    """
    remaining = target
    prime_factors = []
    while remaining > 1:
        factor = find_one_factor(remaining)
        if factor is None:
            prime_factors.append(remaining)
            break
        while remaining % factor == 0:
            prime_factors.append(factor)
            remaining //= factor

    divisors = {1}
    for p in set(prime_factors):
        exponent = prime_factors.count(p)
        expanded = set()
        power = 1
        for _ in range(exponent + 1):
            for d in divisors:
                expanded.add(d * power)
            power *= p
        divisors = expanded
    return sorted(divisors)


def main():
    parser = argparse.ArgumentParser(
        description="Factor a number via w(T)=e^((pi/i)*T-ln T), T=target/N, "
                    "using native complex arithmetic (no manual sin/cos)."
    )
    parser.add_argument("target", type=int, help="number to factor (target >= 2)")
    parser.add_argument("-n", "--candidate", type=int, default=None, help="show Re/Im for one specific candidate N")
    parser.add_argument("-q", "--quiet", action="store_true", help="only print the divisor list")
    args = parser.parse_args()
    if args.target < 2:
        parser.error("target must be >= 2")

    t0 = time.perf_counter()
    divisors = find_divisors(args.target)
    elapsed = time.perf_counter() - t0

    if args.candidate is not None:
        n = args.candidate
        re, im = w(n, args.target)
        flagged = abs(im) < IMAG_TOL
        true_factor = args.target % n == 0
        sign = "+" if im >= 0 else "-"
        print(f"w({n}/{args.target}) = {re:.6f} {sign} {abs(im):.6f}i")
        if flagged:
            print(f"N={n} lands on the real axis -- reveals target/N = {args.target // n}")
        else:
            print(f"N={n} does not land on the real axis (Im ~ {im:.6f})")
        print(f"N divides target: {true_factor}")
        print()

    is_prime = len(divisors) == 2
    print(f"target = {args.target}")
    print(f"sqrt(target) bound = {math.isqrt(args.target)}")
    print(f"divisors ({len(divisors)}): {divisors}")
    print(f"prime: {is_prime}")
    if not args.quiet:
        print(f"elapsed: {elapsed:.4f}s")


if __name__ == "__main__":
    main()
