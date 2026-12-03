"""Simple deterministic Caesar cipher verification script."""


def shift_text(text: str, shift: int) -> str:
    out = []
    for ch in text:
        if "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 + shift) % 26 + 65))
        elif "a" <= ch <= "z":
            out.append(chr((ord(ch) - 97 + shift) % 26 + 97))
        else:
            out.append(ch)
    return "".join(out)


def main() -> None:
    msg = "Malbolge-Capstone-2026"
    enc = shift_text(msg, 7)
    dec = shift_text(enc, -7)
    print(enc, dec)


if __name__ == "__main__":
    main()
