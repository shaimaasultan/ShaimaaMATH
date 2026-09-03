"""Circle Factor — command-line port of tools/circle-factor.html.

w(T) = e^(pi/(Ti) - ln T) lands exactly on the real axis whenever T = 1/n
for a whole number n. Feed it T = N/target instead of a bare candidate,
and that condition becomes target/N is a whole number -- exactly N
dividing target. Mathematically identical to N mod target == 0, reached
by routing the check through the circle instead.

Two optimizations, both inherited from the geometry rather than added to
it: any factor pair (a,b) with a*b=target has min(a,b) <= sqrt(target)
(the same reason factor_peel.py stops there), so the scan only needs
N=1..sqrt(target), with every larger factor recovered as the complement
target/N. And a hit is decided entirely by the imaginary part (sin); the
real part (cos) is computed only once a factor is confirmed, to reveal it.
"""

import argparse
import math
import time

SIN_TOL = 1e-9
ZERO_TOL = 1e-6


def w_stable(n, target):
    """Full w(n/target): (real part, imaginary part, radius=target/n)."""
    x = target / n
    x_reduced = x - 2 * math.floor(x / 2)  # sin/cos have period 2 in x, keeps the argument small
    re = x * math.cos(math.pi * x_reduced)
    im = -x * math.sin(math.pi * x_reduced)
    return re, im, x


def is_factor_fast(n, target):
    """Hot-path check: Im(w(n/target)) == 0, without computing cos."""
    x = target / n
    x_reduced = x - 2 * math.floor(x / 2)
    return abs(math.sin(math.pi * x_reduced)) < SIN_TOL


def find_divisors(target):
    bound = math.isqrt(target)
    divisors = []
    for n in range(1, bound + 1):
        if is_factor_fast(n, target):
            divisors.append(n)
            complement = target // n
            if complement != n:
                divisors.append(complement)
    return sorted(divisors)


def main():
    parser = argparse.ArgumentParser(
        description="Factor a number via the circle construction w(T)=e^(pi/(Ti)-ln T), T=N/target."
    )
    parser.add_argument("target", type=int, help="number to factor (target >= 2)")
    parser.add_argument("-n", "--candidate", type=int, default=None, help="show detail for one specific candidate N")
    parser.add_argument("-q", "--quiet", action="store_true", help="only print the divisor list")
    args = parser.parse_args()
    if args.target < 2:
        parser.error("target must be >= 2")

    t0 = time.perf_counter()
    divisors = find_divisors(args.target)
    elapsed = time.perf_counter() - t0

    if args.candidate is not None:
        n = args.candidate
        re, im, radius = w_stable(n, args.target)
        flagged = abs(im) < ZERO_TOL
        true_factor = args.target % n == 0
        sign = "+" if im >= 0 else "-"
        print(f"w({n}/{args.target}) = {re:.4f} {sign} {abs(im):.4f}i")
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
