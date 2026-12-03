"""Check normalized palindromes deterministically."""


def is_palindrome(word: str) -> bool:
    cleaned = "".join(ch.lower() for ch in word if ch.isalnum())
    return cleaned == cleaned[::-1]


def main() -> None:
    words = ["radar", "capstone", "level", "malbolge", "civic"]
    hits = [w for w in words if is_palindrome(w)]
    print("PALINDROMES:", ",".join(hits))


if __name__ == "__main__":
    main()
