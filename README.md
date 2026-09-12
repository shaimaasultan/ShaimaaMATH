# Sawtooth Sieve — Number Theory as Gear Geometry

A small family of interactive tools that grew out of a single GeoGebra experiment: what happens if you draw `x mod T` as a literal sawtooth — a "tooth" of width `T`, slope 1, resetting to zero — and then start asking real number-theory questions by *looking* at it instead of computing it?

It turns out almost everything from trial division to the Chinese Remainder Theorem — and even the question of when `mod` itself can be undone, or why a number's own digits hint at what divides it — falls out of one fact: **every tooth has slope exactly 1, always.** That single constraint is the throughline for all nineteen tools below.

## The tools

| Tool | Idea |
|---|---|
| [`tools/sawtooth-sieve.html`](tools/sawtooth-sieve.html) | Trial division as tooth-packing: does a tooth of width `T` tile cleanly into `[0, N]`? Scan `T` from 2 to `√N`. |
| [`tools/divisor-ramps.html`](tools/divisor-ramps.html) | The same test, but `T` slides continuously instead of stepping — `N mod T` as one static curve. |
| [`tools/sieve-combs.html`](tools/sieve-combs.html) | Flip which variable is fixed: one comb per small prime, window `N` grows — the Sieve of Eratosthenes, drawn. |
| [`tools/interval-combs.html`](tools/interval-combs.html) | The window `[M, N]` no longer starts at 0. Does a comb boundary land inside it, and does `T` divide the gap `N−M`? Two different questions. |
| [`tools/gear-fusion.html`](tools/gear-fusion.html) | Several gears overlaid at once. They fuse into one line exactly at multiples of `LCM(all T)` — the geometric heart of gear/cycle alignment. |
| [`tools/gear-fusion-teeth.html`](tools/gear-fusion-teeth.html) | The original diagonal-tooth rendering of Gear Fusion, kept alongside the tick-only version for the more direct "parallel or identical" picture. |
| [`tools/wheel-count.html`](tools/wheel-count.html) | Exact prime counting via wheel factorization — no scanning, just `full_periods × density + remainder`. |
| [`tools/crt-gears.html`](tools/crt-gears.html) | The full Chinese Remainder Theorem: each gear targets its own remainder, not just zero. |
| [`tools/fold-ratio.html`](tools/fold-ratio.html) | Generalizes mod and the original construction into one dial `m = K/P`. Below `m=2` it's lossy, at exactly `m=2` it's a perfect bijection, above it stays injective but opens gaps. |
| [`tools/factor-peel.html`](tools/factor-peel.html) | Trial division run to completion: the moment a tooth-width tiles cleanly, peel it off and shrink the segment, re-testing the same `T` until only a prime remains. |
| [`tools/digit-weights.html`](tools/digit-weights.html) | `N mod T` decomposed by place value — each digit carries a fixed weight `10ᵏ mod T`, and sweeping one digit through 0–9 shows exactly which values would make `N` divisible by `T`. |
| [`tools/repdigit-comb.html`](tools/repdigit-comb.html) | Build a number from one digit repeated `L` times (`55555`, `7777777`, …) and test every divisor up to a bound — `√N` by default, but overridable to stop early or push out to `N/2` and beyond. |
| [`tools/divisor-comb.html`](tools/divisor-comb.html) | The same bound-parameterized scan, minus the digit-repeat — type any whole number directly (`555555222222`, or anything else) and test its divisors. |
| [`tools/block-comb.html`](tools/block-comb.html) | Repeat a whole block of digits (not just one) `k` times — `R(k)`, a block-built repunit, divides the result no matter what's in the block, proven live by sweeping every possible block. |
| [`tools/block-factor.html`](tools/block-factor.html) | Trial division seeded with primes drawn from repeating-block repunits — any number sharing that hidden periodic structure gets peeled almost instantly. |
| [`tools/bucket-split.html`](tools/bucket-split.html) | Every number splits into `Last(T,M) + Mod(T,M)` — see the bucket it rounds into, when that bucket is a clean repdigit, and exactly what's lost keeping only one half. |
| [`tools/circle-fusion.html`](tools/circle-fusion.html) | Gear Fusion redrawn as rotation — each period is a point circling its own ring, and every gear lines up on the reference ray together exactly at multiples of `LCM(all T)`. |
| [`tools/circle-factor.html`](tools/circle-factor.html) | The circle finally aimed at a real number — feed it `T=N/target` and it lands on the real axis exactly when `N` divides `target`, verified against direct division on every candidate. |
| [`tools/prime-gear.html`](tools/prime-gear.html) | A `D`-tooth gear where every unit step turns the point by exactly `π/D` radians, for any `D` at all. Feed primes in directly and read their gaps off as exact angles — `Δ·180°/D` — coloured by the same `±1 mod 6` sign branch the prime-gap density work already proved is the only real structure there. |

All nineteen tools live in [`tools/`](tools/) and are fully self-contained — open any of them directly in a browser, no build step, no server.

[`python/`](python/) has command-line ports of Factor Peel, Block Factor, and Circle Factor — no browser required, and each one pushes the same idea in a different direction:

```bash
python python/factor_peel.py 180                          # the base algorithm, full narration
python python/factor_peel.py 997 -q                        # -q / --quiet: just the factorization

python python/factor_peel_segmented.py 1 100000 -q         # factor a whole range [M, N] at once
python python/factor_peel_stream.py 360360                 # yield one factor at a time, as found
python python/factor_peel_parallel.py 999962000357 -w 4    # split the divisor search across processes

python python/block_factor.py 909090909090                 # factor, seeded with repeating-block primes
python python/block_factor.py 1001001001001001 -q          # resolves entirely from the candidate list
python python/block_factor.py -l -p 12                      # just print the period-12 candidate list

python python/gear_rank.py 909090909090 --compare           # tries digit-weight-ranked order (spoiler: no different)
python python/gear_probability_estimate.py 909090909090 -p 24 -f 0.4 --verify   # sampled estimate vs exhaustive

python python/circle_factor.py 35 -n 5                       # factor via the circle, with one candidate's detail
python python/circle_factor.py 100000                        # sqrt(target)-bounded, resolves in under a millisecond
```

`factor_peel_segmented.py` is the odd one out in the best way: instead of repeating the base algorithm's `√N` trial division once per number, it computes primes up to `√N` a single time and sweeps each one across the whole window — reusing `first(M, T)` from Interval Combs to find where each prime's first hit lands. Same asymptotic win as the Sieve of Eratosthenes over one-at-a-time primality testing; measured about 36× faster than calling `factor_peel.py` on every number in `[1, 100000]` individually.

`block_factor.py` mirrors `tools/block-factor.html` exactly: build a candidate prime list from every divisor of a period (`-p`, default 12), then peel those primes from `N` before falling back to ordinary sequential trial division. `-l` prints the candidate list on its own, with each prime's source (`W=width,k=divisor`) traced back to the `R(k)` it came from.

Two more scripts push Block Factor further — one confirms a hypothesis fails, one turns exhaustive search into a genuinely fast estimate:

`gear_rank.py` tests whether Digit Weights' exact `N mod T` formula could rank candidate divisors by "probability of hitting zero," trying likely ones before unlikely ones. It can — the probability is computable exactly, verified against direct enumeration — but the honest result is that it **never actually reorders anything**: `1/T` already decreases in `T` faster than any digit-weight deviation can overturn it, so "most likely first" and "smallest first" are the same list, always. Verified for digit-lengths 1 through 5 against plain ascending order: exact match, every time. The script says so plainly in its own output rather than pretending a reorder happened.

`gear_probability_estimate.py` is the version that actually pays off, in a narrow but real way: for a highly composite period (`-p 24`, `-p 60`, …), the population of `(width, k)` pairs Block Factor checks exhaustively can get large enough that building it fully is the slow part, not testing it against `N`. Sampling a fraction of that population (`-f`) instead gives two honestly-separated answers — CONFIRMED factors (exact; finding one is as certain as the exhaustive search) and a Wilson-interval ESTIMATE for how many more hits the untested pairs would likely add. Measured against the exhaustive search with `--verify` across five random seeds (period 24, same structured 12-digit number): the full 21-pair population reliably takes about `0.48s` to build, while an 8-pair (40%) sample ranged from `0.001s` to `0.09s` — roughly 5× to 500× faster, averaging around 25× — because only 2–3 of the 21 pairs are ever slow to factor, and sampling often (not always) skips them. It found all 6 real factors in every trial. On a number with no periodic structure at all, it correctly found nothing, with an estimate range that includes zero.

`circle_factor.py` mirrors `tools/circle-factor.html` exactly, including both of its optimizations: the scan only checks `N` up to `√target`, with every larger factor recovered as the complement `target/N`, and detecting a hit uses only the imaginary part — the real part is computed just once, to reveal a confirmed factor's value. `-n` shows one candidate's full complex value alongside the divisor list; without it, a target like `100000` resolves in well under a millisecond.

One structural blind spot applies no matter the sample size: `R(k)` is always congruent to `1 mod 10` (every term but the leading `1` is a multiple of the base), so it can never be divisible by `2` or `5` — a number ending in `0` or `5` shows zero structural hits even at a 100% sample, which is a correct answer to "does this have repeating-block structure," not "does this have small factors." The script checks `2` and `5` directly and says so up front, and `--verify` distinguishes primes that are *structurally impossible* to find this way from ones that simply don't fit the chosen period.

## Why slope 1 is the whole story

`x mod T` is normally written `x − T·⌊x/T⌋`. Plotted against `x`, it's a straight line of slope 1 that resets to 0 every `T` units — a tooth. Two consequences drive the entire project:

1. **A tooth is fully determined by where it resets.** Since the slope never changes, knowing the reset positions (the multiples of `T`) reconstructs the whole curve. The diagram can be reduced to a comb of vertical ticks with zero loss of information — which is exactly how Gear Fusion ended up looking, once that redundancy was noticed and removed.
2. **Two teeth from different gears are either parallel or identical.** Same slope, different offsets ⇒ the lines never cross. They can only ever be the *same* line, and that happens exactly where both gears reset simultaneously — a common multiple of both periods. This one observation is the geometric proof behind every "gear alignment" result in the project, all the way up to CRT.

## From one number to a whole sieve

The first four tools all ask "does `T` divide `N`?" from different angles — fixed `N` vs. fixed `T`, stepped vs. continuous, anchored at 0 vs. an arbitrary window. Sieve Combs turns that into the Sieve of Eratosthenes by fixing several *prime* `T`s and sweeping `N` upward. Wheel Count pushes it one step further: because the sieve's pattern repeats *exactly* every `LCM(primes)`, counting survivors becomes closed-form arithmetic — `⌊N/period⌋ × density + (a direct check of whatever's left over)` — provably exact as long as `N` stays under the square of the next prime you haven't included yet.

## From primality test to full factorization

Sawtooth Sieve stops at one question: does a single `T` tile `[0, N]` cleanly? `factor-peel.html` keeps asking it. The moment some `T` tiles cleanly, that's a factor — peel it off by shrinking the segment to `N/T`, then go straight back to testing that *same* `T` again, since a prime factor can appear more than once (`180 = 2×2×3×3×5`, not just `2×3×5`). Only advance to `T+1` when the current `T` leaves a leftover sliver.

The stopping rule gets sharper with every peel, not just applied once: stop trying new `T` the moment `T² >` whatever's currently left. That's the same `√N` boundary from Sawtooth Sieve, but recomputed fresh at each layer — after peeling off a factor, the remaining number is smaller, so the cutoff for the *next* candidate `T` shrinks right along with it. Whatever's left when the loop ends has no divisor of its own below its square root, which makes it prime by definition — the last factor, found without any further testing.

## Gear alignment and the subset-LCM ladder

Gear Fusion overlays several gears and finds where they all reset together — every multiple of `LCM(T₁,…,Tₙ)`. But partial alignments (some gears reset together, not all) aren't coincidence either: every one sits exactly on the LCM of whichever *subset* of gears lines up there. A subset's LCM always divides any larger subset's LCM it sits inside, so a high-tier alignment automatically satisfies every lower tier too — climbing the ladder from pairs, to triples, up to the full set is one mechanism (call it *promotion*), not a new rule at each step.

## The Chinese Remainder Theorem

Gear Fusion's "everyone resets to zero together" is a special case of something more general. The full theorem:

> Given moduli `T₁, …, Tₙ` and target remainders `r₁, …, rₙ`, find `x` such that `x ≡ r₁ (mod T₁)`, `x ≡ r₂ (mod T₂)`, …, `x ≡ rₙ (mod Tₙ)` — all at once.

Geometrically: instead of asking when every gear hits *its own* zero simultaneously, ask when gear 1 sits at height `r₁` *at the same moment* gear 2 sits at height `r₂`, and so on. If the moduli are pairwise coprime, a solution always exists and is unique modulo `LCM(T₁,…,Tₙ)`. If they aren't coprime, a solution exists only when the targets agree wherever the moduli share a factor — otherwise there's no `x` at all.

**Building the solution, one gear at a time.** `crt-gears.html` constructs it directly rather than quoting the closed-form theorem: start with `x ≡ r₁ (mod T₁)`, and fold in each remaining gear by jumping forward until the running candidate also satisfies it — using the exact same `First(M, T)` "next boundary at or after `M`" formula from Interval Combs, just re-applied at a *growing* combined period each step. Concretely, for `x ≡ 2 (mod 3)`, `x ≡ 3 (mod 5)`, `x ≡ 2 (mod 7)`:

```
Start:            x ≡ 2 (mod 3)              →  candidate = 2,  period = 3
Add x ≡ 3 (mod 5): First(2−3, 5) + 3 = 8      →  candidate = 8,  period = 15
Add x ≡ 2 (mod 7): First(8−2, 7) + 2 = 23     →  candidate = 23, period = 105
```

`x ≡ 23 (mod 105)` is the unique simultaneous solution. Each step is a direct reuse of "find the next multiple of `T` at or after `M`," just shifted by the target remainder and re-run against a period that's grown to include every gear folded in so far.

**Consistency, not just existence.** When two moduli share a common factor `g = gcd(Tᵢ, Tⱼ)`, a shared solution only exists if the two targets agree mod `g` — checked at every step before combining. `x ≡ 2 (mod 4)` and `x ≡ 2 (mod 6)` are consistent (`gcd(4,6)=2` divides `2−2=0`) and combine to `x ≡ 2 (mod 12)`. `x ≡ 1 (mod 4)` and `x ≡ 2 (mod 6)` are not (`gcd(4,6)=2` does not divide `1−2=−1`) — no `x` satisfies both, ever, and the tool says so explicitly rather than guessing.

**First and Last, one level up.** Once the single solution `x₀` and its period `P = LCM(all T)` are known, the general solution set is `{x₀, x₀+P, x₀+2P, …}` — itself just another sawtooth with period `P`. Finding the first or last member of *that* set inside an arbitrary window `[M, N]` reuses `First(M, T)` and `Last(N, T)` again, now with `T = P` and everything shifted by `x₀`: `First(M−x₀, P) + x₀` and `Last(N−x₀, P) + x₀`. The same one formula, composed on itself, answers "where's the boundary" at every level of the whole project — from a single tooth, to a full gear system, to the unique point where an entire set of simultaneous congruences agrees.

## The fold ratio: when is mod reversible?

Every tool above treats `x mod T = x − T·⌊x/T⌋` as fixed — the multiplier on `⌊x/T⌋` is always `T` itself. The original GeoGebra construction this whole project started from used a *different* multiplier: `x − 2T·⌊x/T⌋`, a descending staircase instead of a bounded sawtooth. `fold-ratio.html` asks the obvious next question: what if that multiplier is a free parameter?

Write the operation as `f(x; P, K) = x − K·⌊x/P⌋` and the ratio `m = K/P`. Plain mod is `m = 1`. The original construction is `m = 2`. Everything in between and beyond is one continuous dial:

- **`m = 1` (mod):** maximally lossy. Every period folds onto the exact same range — `⌊x/P⌋` changes, but the output range doesn't move at all, so collisions are everywhere.
- **`0 < m < 2`, `m ≠ 1`:** still lossy. Consecutive periods overlap, just not completely — some outputs are shared by two different inputs, some aren't.
- **`m = 2` (the original construction):** the exact threshold. Consecutive periods sit exactly edge-to-edge with no overlap and no gap — a perfect bijection onto all of `ℤ`. This is the one point on the whole dial where `mod`-like folding loses nothing.
- **`m ≤ 0` or `m > 2`:** injective again (no two inputs share an output) but, past `m = 2`, no longer surjective — real integers go unreached, opening gaps.

The threshold falls out of comparing period width to output-shift per period: with `D = K − P`, each period contributes the output range `[n·D, n·D + P)`. Those ranges overlap when `|D| < P` and sit exactly adjacent when `|D| = P` — which is precisely `m = 0`, `m = 2`, or `m = 1` (the degenerate `D = 0` case, total collapse rather than adjacency).

**The inverse, where it exists.** In the injective regime, `n = ⌈−y / D⌉` picks out the unique period a given output `y` could have come from, and `x = y + n·K` recovers the input. This round-trips exactly for `m = 2` (verified across a wide scan — zero mismatches) and for any `m ≥ 2` or `m ≤ 0`. Feed the same formula a `y` from the lossy zone — say `m = 1.2` — and it still returns *an* `x`, just not necessarily the right one: at `P = 10`, both `x = −37` and `x = −49` map to `y = 11`, so no formula, however constructed, could tell which one produced it. The tool shows this directly rather than just asserting it — pick any `x`, and the reverse panel either confirms an exact recovery or shows the mismatch and names the colliding pair.

## Why a number's own digits hint at what divides it

Every tool above computes `N mod T` from `N` as a whole. But `N` in decimal is itself already a sum — `N = Σ dᵢ · 10ⁱ` — and remainders distribute over sums: `N mod T = Σ dᵢ · (10ⁱ mod T)`, all reduced mod `T`. Each digit position carries its own fixed **weight**, `10ⁱ mod T`, completely independent of what digit actually sits there. `digit-weights.html` makes that weight sequence the whole show.

The weights only ever do one of two things:

- **`T` shares a factor with 10:** the weights hit zero and stay there. `10¹ ≡ 0 (mod 2)`, so every digit past the ones place contributes nothing — divisibility by 2 really is just "check the last digit." `10² ≡ 0 (mod 4)` and `(mod 25)`, so those need the last two digits; `10³ ≡ 0 (mod 8)` needs the last three. Every "just look at the last few digits" shortcut anyone's ever taught is this case.
- **`T` is coprime to 10:** the weights cycle forever with period `ord_T(10)`, the multiplicative order of 10 mod `T`. When that period is 1, every digit gets weight 1 and `N mod T` is just the **digit sum** — which is exactly why that trick works for 3 and 9 (`10 ≡ 1` in both). When the period is 2, weights alternate `1, −1`, giving the **alternating digit sum** rule for 11 (`10 ≡ −1`). Every other coprime `T` (7, 13, 17, …) has its own longer, unnamed weight cycle — the mechanism is identical, it just never got a rule in a textbook.

**One digit's contribution, isolated.** Pick any digit of `N`, hold every *other* digit fixed, and sweep that one digit through 0–9: `N mod T` moves in fixed steps of that digit's weight. For `N = 2736589`, `T = 19`: the third digit from the left is a `3`, sitting at the `10⁴` place, where the weight works out to `10⁴ mod 19 = 6`. Swap that one digit through every other value 0–9 and exactly one of them keeps the number divisible by 19 — the `3` that's already there:

```
digit → N            N mod 19
  0   → 2706589        1
  1   → 2716589         7
  2   → 2726589        13
  3   → 2736589         0   ← the digit N actually has
  4   → 2746589         6
  5   → 2756589        12
  ...
```

That's the honest version of "this digit gives it a divisor": no single digit *creates* divisibility by itself — the other six digits already sum to a fixed residue mod 19, and the one digit at that position is the unique value (here) that cancels it out. Change the digit, change the cancellation, lose the factor. The tool's sweep panel runs this for any digit of any number against any `T`, so that claim is something to check rather than take on faith.

## Repdigits: what happens when every digit is the same one

`digit-weights.html` asks what one digit contributes. `repdigit-comb.html` asks the opposite question: build a number where *every* digit is identical — `d` repeated `L` times (`5` → `55555`, `7` → `7777777`) — and see what falls out of the pure repetition. Every candidate divisor from 1 up to `√N` gets tested; anything larger would have to pair with a factor smaller than `√N`, already caught on the way there — the same complete-coverage argument Sawtooth Sieve makes for a single number, just run to find every factor instead of stopping at the first one.

A repdigit is exactly `d` times a **repunit** — a string of `L` ones: `ddd…d = d × (10^L − 1)/9`. That reconnects straight to Digit Weights' weight cycles: for almost every prime `p` coprime to 10, `p` divides the repunit of length `L` exactly when `ord_p(10)` — that same weight-cycle period — divides `L`. Checked this against brute force before trusting it (291 cases, 0 mismatches) and immediately found the one exception: `p = 3` doesn't follow the order rule at all. `10 ≡ 1 (mod 3)` makes `ord_3(10) = 1`, which would wrongly predict 3 divides *every* repunit — but `3 ∤ 111` is false and `3 ∤ 1` is true, so that can't be right. The actual reason is that 3 also divides the 9 in the repunit's own denominator, which (via the Lifting-the-Exponent lemma) makes `3 | R_L` track `3 | L` directly instead — the ordinary digit-sum rule, not the order rule. One coprime prime, and it's the odd one out even inside its own family of shortcuts.

For numbers with a lot of digits, testing every `T` up to `√N` can mean hundreds of thousands of candidates — still fast (a 12-digit repdigit's full scan finishes in well under a second), but too many rows to put in an HTML table. The tool always completes the *full* scan regardless — every real divisor gets found and listed with its cofactor — and only caps how much of the raw remainder table it renders, so nothing about the result is ever approximate.

**The bound is a parameter, not a constant.** `√N` is the *complete* range — the minimum needed to guarantee every factor gets found — but it's not the only range worth looking at. Set the bound lower for a quick partial check (any factor found is still real, but failing to find one no longer proves N is prime — the tool says "inconclusive" rather than guessing), or push it out past `√N` — up to `N/2`, or anywhere else — to see further, capped at 2,000,000 candidates so the page stays responsive regardless of what's typed in.

`divisor-comb.html` strips away the one repdigit-specific piece — building `N` from a digit — and leaves everything else: bound, cofactors, the inconclusive-vs-prime distinction, all of it. Type any whole number in directly and it's the exact same scan.

## Repeating a whole block, not just a digit

Started from a concrete observation: `101010, 202020, …, 909090` — any digit, followed by `0`, repeated three times — are all divisible by 3, 7, 13, and 37, regardless of which digit you picked. That's the repunit fact from the section above, one level up: `X0` repeated 3 times is `10X × R₁₀₀(3)`, where `R₁₀₀(k) = (100^k−1)/99` is a repunit built from 2-digit blocks in base 100 instead of single digits in base 10. `R₁₀₀(3) = 10101 = 3×7×13×37`, and since that factor doesn't involve `X` at all, it divides the number no matter what `X` is.

The next question sharpened it: does the block need to end in `0`? No — `X1X1X1 = (10X+1) × 10101` divides by the same four primes for every `X`, because the block's actual *value* never enters into `R₁₀₀(3)`. Checked all 100 possible 2-digit blocks repeated 3 times, not just the two families above: every one of them is divisible by 3, 7, 13, 37, with zero exceptions. The trailing-zero case only looked special because it stacks a *second*, unrelated reason on top — "ends in 0" is the ordinary Digit Weights rule for divisibility by 2 and 5, riding alongside the repeating-block rule rather than replacing it. Since `gcd(10101, 10) = 1`, the two reasons multiply cleanly: `101010`'s 64 divisors are exactly the 16 divisors of `10101` times the 4 divisors of `10`, one for one, with no overlap.

**The same fact, from the digit-weight side.** Digit Weights says `N mod T = Σ dᵢ·(10ⁱ mod T)`. Split a 6-digit `ABABAB` number's positions into "always `A`" (2,4,6) and "always `B`" (1,3,5), and that sum collapses to `N mod T = A·(weight sum at A's positions) + B·(weight sum at B's positions)`. For `T ∈ {3,7,13,37}`, *both* weight sums come out to exactly 0 mod `T` — because they're just `10 × R₁₀₀(3)` and `R₁₀₀(3)` themselves — so `N mod T = 0` regardless of what `A` and `B` actually are. Verified this expanded digit-weight formula against direct computation across every combination of 6 fixed digits, 5 test moduli, and all 10 free-digit values: 300 cases, 0 mismatches. The block-factoring view and the digit-weight view aren't two different facts — they're the same sum, one compressed and one expanded.

`block-comb.html` builds this directly: pick a block width and how many times to repeat it, and it shows `R(k)` — the guaranteed, block-independent factor — fully factored, then layers a specific block on top to show what extra factors *that* block contributes beyond what `R(k)` already promised. A sweep panel proves the independence live: hold the modulus fixed and cycle through every possible block value, and if the modulus divides `R(k)`, every single row lands on remainder 0. Width 1 is exactly Repdigit Comb — a single digit is just a block of width 1.

**Repeat counts nest.** `2 | 4`, so `77`'s divisors `{1,7,11,77}` are all still divisors of `7777` — but `7777 = 7×11×101` has four more (`101, 707, 1111, 7777`) that `77` never had. That's not a coincidence: whenever `k₁ | k₂`, `R(k₁)` divides `R(k₂)` exactly (it follows from `aᵐ−1` always being divisible by `a−1`), so a longer repeat count strictly inherits a shorter one's guarantees and adds a fresh tier on top. Verified across 70 `(k₁,k₂)` pairs at two different block widths, zero exceptions.

**Squaring a block-repunit gives a ramp, exactly like `111² = 12321`.** `10101` is `111`'s exact structure, just built from 2-digit blocks (base 100) instead of single digits — so `10101² = 102030201` follows the identical `[1,2,3,2,1]` ramp, just sitting in 2-digit slots instead of 1-digit ones. Multiplying that ramp by a single digit (`909090 = 9×101010`, so `909090 × 101010 = 9 × 101010²`) scales every ramp value by that digit and drops it straight into its slot with no carrying — `9×[1,2,3,2,1,0] = [9,18,27,18,9,0]` becomes `91827180900` digit-for-digit, verified against direct multiplication.

That does *not* mean arbitrary numbers factor into these blocks, though — every repeating-block number (`k≥2`) is composite by construction, so a product of them is always composite, and no prime can ever be represented that way. `X0X0X0 × Y0Y0Y0` for single-digit `X,Y`, for instance, reaches only 36 distinct 12-digit numbers out of the roughly 900 billion that exist.

**Turning the discovery into a shortcut.** `block-factor.html` takes the whole family's central finding and points it at ordinary factoring: pick a period `P`, and every divisor of `P` builds an `R(k)` (widths 1–3) whose prime factors — `3, 7, 11, 13, 19, 37, 73, 101, 137, 9901, …` — get collected into one candidate list. Factoring `N` then means peeling that curated list first, before ever falling back to sequential trial division. A number with real periodic structure (`909090909090`, or `1001001001001001`, which factors completely from the candidate list alone) gets resolved almost immediately; a number with no such structure (`999962000357 = 999979 × 999983`) just falls through to the ordinary search, no worse off than Factor Peel would've been. Verified against brute-force factorization across five test numbers, all exact matches, all confirmed complete.

## The other half of the split: Last and Mod together

Every tool up to here reaches for `Mod(T, M)` — the leftover. `Last(T, M) = T − Mod(T, M)` is the other half: the largest multiple of `M` at or below `T`, the same "round down to a multiple" formula from Interval Combs' `First`/`Last`, just aimed at any modulus instead of the original tooth width.

Point it at a repunit and Repdigit Comb falls right out of it: `Last(T, R(k))` is always `⌊T/R(k)⌋ × R(k)`, and whenever that quotient is a single digit, the result *is* that digit repeated `k` times — a repdigit, produced by nothing more than rounding down. Push `T` past the point where the quotient goes into double digits (or below where it hits zero), and the clean repdigit breaks — verified across the full range of digit-lengths where it holds and doesn't.

What decides `Last(T,M)` turned out not to reduce to any small piece of `T` — not the first digit, not the last, not first-and-last together, not even first-digit-plus-length. Every one of those was tested directly against counterexamples and failed: two 7-digit numbers sharing both endpoints landed in different buckets outright. The only thing that actually determines the bucket is `T`'s full value relative to multiples of `M` — coarser than an exact remainder, but still a global property, not a local one.

That coarseness is exactly why `Last` alone can't be undone. `Last(T,M) + Mod(T,M) = T` always, so keeping only `Last` throws away the entire `Mod` — every one of the `M` numbers from `Last` up to `Last + M − 1` produces the identical `Last`, with nothing to tell them apart. It's the same lossiness Fold Ratio found at `m=1`, just arrived at from the opposite direction: there, keeping `y` lost which `x` produced it; here, keeping the bucket loses where inside it `T` actually sat.

## A detour through the complex plane, and back to rotation

`e^(π/(xi) − ln x)` traces a circle: split the exponent into real and imaginary parts and `|e^w| = e^(Re(w))` does all the work — `e^(−ln x) = 1/x` sets the radius, `e^(−πi/x)` is a pure rotation that never touches it, so the point always sits at distance `1/x` from the origin. Divide two of these (`a` and `b`) and the radii divide the same way ordinary numbers do: `Z = b/a`, verified numerically across several pairs.

The natural next question — can this locate factors of a number, geometrically? Tested three different triangle constructions (`origin, w(a), w(b)`; `w(a), w(b), w(N)` via product, sum, and argument-sum relationships) against the true factor pairs of 35. None of them showed anything special at the true factors — every quantity varies smoothly as `a` moves across the real line, with no jump landing on the integer divisors. The reason is structural, not a failed search: `e^x` and `ln x` are both smooth, analytic functions, and divisibility is a discrete, jump-shaped fact (`N mod a = 0`). An analytic function has no mechanism to encode a jump — that's exactly why every tool in this project reaches for the sawtooth's sharp reset instead of a smooth curve.

What the circle picture *does* capture cleanly is Gear Fusion's own alignment fact, redrawn. A point at angle `2πX/T`, circling back to the same spot every `T` steps of a moving `X`, resets in exactly the same rhythm the sawtooth's tooth does — verified exhaustively that multiple such points land back at angle 0 simultaneously precisely at multiples of `LCM(all T)`, the identical result Gear Fusion already proved, now visualized as turning hands instead of resetting teeth. `circle-fusion.html` builds this directly: add gears, watch them turn, and see exactly how many degrees each one still has left to rotate before every hand lines up on the reference ray together.

## Finding the one construction that actually works

Every attempt after that hit the same wall from a different angle, and it's worth naming precisely which wall: `x = e^(π/(xi) − ln x)` only ever takes *one* number as input. Checking whether its imaginary part lands on zero, no matter how the check was dressed up — rotation reaching zero, a shrinking spiral returning to its own start, an angle scaled by a candidate divisor, the beat frequency between two running gears, a loop that fed `1/k` back into itself — could only ever be a fact about that single input, never about whether it divides some *separate* target. Each one either fired for everything (a tautology) or fired for almost nothing (missing the true factors entirely) — verified directly in every case, not just argued.

The fix was one substitution: instead of testing a candidate `T` on its own, test `T = N/target`. `Im(w(T)) = 0` exactly when `T = 1/n` for a whole number `n` — a fact about `T` alone, proven from the start of this detour. Substitute `T=N/target` and that condition becomes `n = target/N`, which is a whole number exactly when `N` divides `target`. The two separate numbers — the candidate and the thing being factored — are finally both inside the same formula, and the geometry inherits real divisibility because it was built from it. Checked against direct division across a prime, a highly composite number, and targets up to a million: zero mismatches.

It's still the same fact `N mod target = 0` already gives directly — not a faster way to find factors, the same honest note as `circle-fusion.html` and everything before it. What's different is that this is the first version of the circle picture that's actually *correct*, after several that weren't. `circle-factor.html` builds it: pick a target, sweep candidates, and watch the point land exactly on the real axis precisely at the true divisors — verified live, not asserted.

One implementation note worth keeping for later: computing `Im(w(N/target))` by first computing `T=N/target` and then inverting it back to `1/T` loses precision for large targets — the float round-trips twice. Computing `x = target/N` directly, then reducing `x` modulo 2 before calling `sin`/`cos` (since both have period 2 in `x`), keeps it exact up to targets in the hundreds of thousands.

**Two optimizations, both falling straight out of the geometry.** The circle didn't invent the `√N` search bound — that comes from ordinary algebra about factor pairs (`a×b=N` with `a≤b` forces `a≤√N`), the exact reason Sawtooth Sieve already stops there — but Circle Factor inherits it for free the moment it's testing the same underlying fact: scan `N` only up to `√target`, and recover every larger factor as the complement `target/N`. And since a hit is decided entirely by the imaginary part, the real part (`cos`) never needs computing just to detect one — only to reveal the value once a candidate is confirmed. Both changes verified against 1.1 million-plus `(N, target)` pairs with zero mismatches before shipping; a target of 100,000 that used to mean checking a hundred thousand candidates now resolves in single-digit milliseconds.

---

Author: **Shaimaa Said Soltan** · Built with [Claude](https://claude.ai)
