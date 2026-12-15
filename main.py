# crack-128-factorer: exact factorisation for 2 <= X <= 2**62 - 1.
# Fully deterministic (no randomness): identical input, identical output.
import os
from math import gcd

# Deterministic Miller-Rabin bases, exact for every n < 2**64.
_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def _sieve(limit=1000):
    flags = bytearray(b"\x01") * (limit + 1)
    flags[0] = 0
    flags[1] = 0
    i = 2
    while i * i <= limit:
        if flags[i]:
            start = i * i
            flags[start:limit + 1:i] = b"\x00" * ((limit - start) // i + 1)
        i += 1
    return tuple(i for i in range(2, limit + 1) if flags[i])


_PRIMES = _sieve()
_CACHE = {}


def _is_prime(n):
    if n < 4:
        return n > 1
    if n & 1 == 0:
        return False
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in _BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _rho(n):
    """Pollard-Brent: batched gcd every 128 steps, deterministic c."""
    if n & 1 == 0:
        return 2
    if n % 3 == 0:
        return 3
    c = 1
    while True:
        y = 2
        r = 1
        g = 1
        x = 0
        ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                q = 1
                take = r - k
                if take > 128:
                    take = 128
                for _ in range(take):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def _split(n, out):
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if _is_prime(m):
            out.append(m)
        else:
            d = _rho(m)
            stack.append(d)
            stack.append(m // d)


def _factorise(value):
    cached = _CACHE.get(value)
    if cached is not None:
        return cached
    result = []
    n = value
    for p in _PRIMES:
        if p * p > n:
            break
        while n % p == 0:
            result.append(p)
            n //= p
        if n == 1:
            break
    if n > 1:
        _split(n, result)
        result.sort()
    frozen = tuple(result)
    _CACHE[value] = frozen
    return frozen


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = sorted(name for name in os.listdir(in_dir) if name.endswith(".in"))
    if not names:
        return
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as handle:
        tokens = handle.read().split()
    if tokens:
        count = int(tokens[0])
        values = list(map(int, tokens[1:count + 1]))
    else:
        values = []
    lines = [" ".join(map(str, _factorise(value))) for value in values]
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as handle:
        if lines:
            handle.write("\n".join(lines))
            handle.write("\n")


if __name__ == "__main__":
    main()
