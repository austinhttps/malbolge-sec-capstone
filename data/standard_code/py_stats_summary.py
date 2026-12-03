"""Compute basic summary statistics without external dependencies."""


def summarize(values: list[int]) -> tuple[int, float, int]:
    total = sum(values)
    mean = total / len(values)
    spread = max(values) - min(values)
    return total, round(mean, 2), spread


def main() -> None:
    sample = [14, 22, 19, 31, 28, 17, 25, 30]
    total, mean, spread = summarize(sample)
    print(f"SUM={total};MEAN={mean};SPREAD={spread}")


if __name__ == "__main__":
    main()
