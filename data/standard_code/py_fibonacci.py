"""Compute Fibonacci sequence terms deterministically."""


def fibonacci(n: int) -> list[int]:
    seq = [0, 1]
    for _ in range(2, n):
        seq.append(seq[-1] + seq[-2])
    return seq[:n]


def main() -> None:
    terms = fibonacci(12)
    print("FIB:", ",".join(str(x) for x in terms))


if __name__ == "__main__":
    main()
