import os
from math import gcd, isqrt


def small_primes(limit=1000):
    sieve = bytearray(b"\x01") * limit
    sieve[:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            sieve[i * i :: i] = b"\x00" * len(sieve[i * i :: i])
    return [i for i, ok in enumerate(sieve) if ok]


PRIMES = small_primes()
BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    if n < 2 or n % 2 == 0:
        return n == 2
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in BASES:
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


def pollard_brent(n):
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        ys = 2
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(128, r - k)):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(abs(x - ys), n)
        if g != n:
            return g
        c += 1


def sigma(n):
    counts = {}
    for p in PRIMES:
        if p * p > n:
            break
        while n % p == 0:
            counts[p] = counts.get(p, 0) + 1
            n //= p
        if n == 1:
            break
    stack = [n] if n > 1 else []
    while stack:
        x = stack.pop()
        if x == 1:
            continue
        if is_prime(x):
            counts[x] = counts.get(x, 0) + 1
            continue
        root = isqrt(x)
        if root * root == x:
            stack.append(root)
            stack.append(root)
            continue
        d = pollard_brent(x)
        stack.append(d)
        stack.append(x // d)
    result = 1
    for p, e in counts.items():
        result *= (pow(p, e + 1) - 1) // (p - 1)
    return result


def solve(data):
    values = list(map(int, data.split()))
    if not values:
        return ""
    numbers = values[1 : 1 + values[0]]
    cache = {}
    out = []
    for n in numbers:
        if n not in cache:
            cache[n] = sigma(n)
        out.append(str(cache[n]))
    return "\n".join(out) + "\n"


def main():
    try:
        names = [name for name in os.listdir("/input") if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as f:
            f.write(solve(data))
    else:
        import sys

        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
