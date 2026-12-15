# Strategy

The factorer strips small factors first: a sieve produces every prime up to
1000, and each input is divided by those primes repeatedly, stopping early
once `p * p` exceeds the remaining value. This removes the cheap factors,
including all small multiplicities, before any heavier machinery runs, and it
finishes small inputs outright.

Whatever remains is tested with deterministic Miller-Rabin using the seven
bases 2, 325, 9375, 28178, 450775, 9780504, and 1795265022, which are exact
for every integer below 2^64, so primality is proven, never guessed. The
built-in three-argument `pow` keeps each modular exponentiation in C.

Composite remainders are split with Pollard's rho in Brent's variant. The
product of step differences is accumulated modulo n and a single gcd is taken
every 128 steps, so the expensive gcd runs rarely while the inner loop stays
a couple of modular multiplications. If a batch overshoots (gcd equal to n),
the algorithm backtracks step by step inside that batch to isolate a proper
factor. Prime powers need no special case: rho finds the prime and the
recursive split, guarded by Miller-Rabin at every node, recovers the full
multiplicity without any floating-point square root.

Everything is deterministic: the polynomial constant starts at c = 1 and only
increments if a run fails, there is no randomness anywhere, and identical
input therefore produces byte-identical output. A cache keyed by the input
value makes duplicate numbers free, input is read and parsed in one pass, and
output is assembled with a single join and written once. Imports are kept to
`os` plus `math.gcd` so interpreter start-up stays minimal under the
0.75-second cap.

Deterministic constants only; identical bytes on every run.
