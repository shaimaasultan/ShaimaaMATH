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


def find_divisors(target):
    """Prime-factorize target via the circle test, then build every divisor
    from that factorization.

    Gear promotion: the candidate pointer n never resets between factors.
    Once the smallest factor of the current remaining has been found and
    fully peeled out, the smallest factor of whatever's left can never be
    smaller than it -- if some q less than the just-found factor divided
    the new remaining, q would have divided the *old* remaining too, and
    would already have been found first (dividing out other primes never
    reintroduces a factor of q). So re-testing candidates below where the
    last factor was found is provably wasted work, not just unlikely to
    pay off.

    The escalation bound (start cheap, grow x100, cap at isqrt(remaining))
    also carries over rather than resetting per factor, only ever clamped
    down when a shrunken remaining's own isqrt is smaller than where the
    bound already was. The stop condition is a direct bound >= true_bound
    check -- not a scaled proxy for it -- since reaching that is the only
    thing that actually proves the remaining is prime.
    """
    remaining = target
    prime_factors = []
    while remaining % 2 == 0:
        prime_factors.append(2)
        remaining //= 2

    n = 1
    bound = 100
    while remaining > 1:
        true_bound = math.isqrt(remaining)
        if bound > true_bound:
            bound = true_bound
        found = None
        while True:
            while n < bound:
                n += 2
                if is_factor(n, remaining):
                    found = n
                    break
            if found is not None:
                break
            if bound >= true_bound:
                break  # scanned all the way to sqrt(remaining): remaining is prime
            bound = min(bound * 100, true_bound)
        if found is None:
            prime_factors.append(remaining)
            break
        while remaining % found == 0:
            prime_factors.append(found)
            remaining //= found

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
