"""Sieve of Eratosthenes benchmark for tamper fragility control."""


def sieve(limit: int) -> list[int]:
    flags = [True] * (limit + 1)
    flags[0] = flags[1] = False
    for num in range(2, int(limit**0.5) + 1):
        if flags[num]:
            for mult in range(num * num, limit + 1, num):
                flags[mult] = False
    return [i for i, ok in enumerate(flags) if ok]


def main() -> None:
    primes = sieve(50)
    print("PRIMES:", len(primes), primes[-1])


if __name__ == "__main__":
    main()
