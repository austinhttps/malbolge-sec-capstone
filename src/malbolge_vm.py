"""Sandboxed 10-trit Malbolge virtual machine with step-limit protection."""

from __future__ import annotations

from dataclasses import asdict, dataclass

MEM_SIZE = 59049  # 3**10
VALID_OPCODES = frozenset({4, 5, 23, 39, 40, 62, 68, 81})
XLAT2 = (
    "5z]&gqtyfr$(we4{WP)H-Zn,[%\\3dL+Q;>U!pJS72FhOA1CB6v^=I_0/8|jsb9m<.TVac`uY*MK'X~xDl}REokN:#?G\"i@"
)
CRZ_TABLE = (
    (1, 0, 0),
    (1, 0, 2),
    (2, 2, 1),
)
POW3 = tuple(3**i for i in range(10))


@dataclass
class ExecutionResult:
    """Structured result from a sandboxed Malbolge VM execution."""

    status: str  # "SUCCESS", "TIMEOUT_LOOP", "INVALID_SYNTAX", "RUNTIME_ERROR"
    stdout: str
    steps_executed: int
    error_message: str = ""

    def to_dict(self) -> dict[str, object]:
        """Serialize result to a JSON-friendly dictionary."""
        return asdict(self)


def crz(a: int, d: int) -> int:
    """Compute the 10-trit base-3 'crazy' operation between registers A and [D]."""
    res = 0
    for p in POW3:
        res += CRZ_TABLE[(d // p) % 3][(a // p) % 3] * p
    return res


def rotr(n: int) -> int:
    """Rotate a 10-trit integer one trit to the right."""
    return (n % 3) * 19683 + (n // 3)


def char_for_op(pos: int, op: int) -> int:
    """Return a printable ASCII code (33..126) that encodes `op` at memory index `pos`."""
    x = (op - pos) % 94
    if x < 33:
        x += 94
    return x


def synthesize_printer(target: str) -> str:
    """Synthesize a valid linear Malbolge program that outputs `target` and halts."""
    code: list[str] = []
    a = 0
    pos = 0
    for ch in target:
        want = ord(ch)
        frontier: dict[int, list[int]] = {a: []}
        found: tuple[int, int, list[int]] | None = None
        for depth in range(1, 35):
            p = pos + depth - 1
            nxt: dict[int, list[int]] = {}
            x39 = char_for_op(p, 39)
            x62 = char_for_op(p, 62)
            x68 = char_for_op(p, 68)
            r39 = rotr(x39)
            for cur_a, ops in frontier.items():
                for na, x in ((r39, x39), (crz(cur_a, x62), x62), (cur_a, x68)):
                    if na % 256 == want:
                        found = (na, pos + depth, ops + [x])
                        break
                    if na not in nxt and len(nxt) < 4000:
                        nxt[na] = ops + [x]
                if found is not None:
                    break
            if found is not None:
                break
            frontier = nxt
        if found is None:
            raise ValueError(f"Failed to synthesize Malbolge sequence for {ch!r}")
        a, pos, xs = found
        code.extend(chr(x) for x in xs)
        code.append(chr(char_for_op(pos, 5)))
        pos += 1
    code.append(chr(char_for_op(pos, 81)))
    return "".join(code)


HELLO_WORLD_PROGRAM = synthesize_printer("Hello, World!")


def run_malbolge(
    source: str,
    stdin_data: str = "",
    max_steps: int = 20000,
) -> ExecutionResult:
    """Execute a Malbolge source program inside a bounded 10-trit virtual machine."""
    mem = [0] * MEM_SIZE
    i = 0
    for ch in source:
        if ch.isspace():
            continue
        if i >= MEM_SIZE:
            return ExecutionResult("INVALID_SYNTAX", "", 0, "Program exceeds 59049 words")
        x = ord(ch)
        if not (33 <= x <= 126):
            return ExecutionResult("INVALID_SYNTAX", "", 0, f"Non-printable char code {x} at {i}")
        if (x + i) % 94 not in VALID_OPCODES:
            return ExecutionResult("INVALID_SYNTAX", "", 0, f"Invalid opcode {(x + i) % 94} at {i}")
        mem[i] = x
        i += 1

    if i < 2:
        return ExecutionResult("INVALID_SYNTAX", "", 0, "Program length must be at least 2")

    while i < MEM_SIZE:
        mem[i] = crz(mem[i - 2], mem[i - 1])
        i += 1

    a = 0
    c = 0
    d = 0
    in_idx = 0
    out: list[str] = []

    for step in range(1, max_steps + 1):
        val = mem[c]
        if not (33 <= val <= 126):
            return ExecutionResult(
                "RUNTIME_ERROR",
                "".join(out),
                step,
                f"Non-instruction value {val} at code pointer {c}",
            )

        op = (val + c) % 94
        if op == 4:
            c = mem[d]
        elif op == 5:
            out.append(chr(a % 256))
        elif op == 23:
            if in_idx < len(stdin_data):
                a = ord(stdin_data[in_idx])
                in_idx += 1
            else:
                a = 59048
        elif op == 39:
            a = mem[d] = rotr(mem[d])
        elif op == 40:
            d = mem[d]
        elif op == 62:
            a = mem[d] = crz(a, mem[d])
        elif op == 81:
            return ExecutionResult("SUCCESS", "".join(out), step)
        # op == 68 (or any non-active valid opcode) acts as NOP

        if 33 <= mem[c] <= 126:
            mem[c] = ord(XLAT2[mem[c] - 33])

        c = (c + 1) % MEM_SIZE
        d = (d + 1) % MEM_SIZE

    return ExecutionResult("TIMEOUT_LOOP", "".join(out), max_steps, "Exceeded max_steps")


def self_test() -> ExecutionResult:
    """Verify that the VM executes Hello, World! cleanly with SUCCESS."""
    res = run_malbolge(HELLO_WORLD_PROGRAM)
    assert res.status == "SUCCESS", f"Expected SUCCESS, got {res.status}: {res.error_message}"
    assert res.stdout == "Hello, World!", f"Expected 'Hello, World!', got {res.stdout!r}"
    return res


if __name__ == "__main__":
    result = self_test()
    print(
        f"[malbolge_vm self_test] status={result.status} "
        f"steps={result.steps_executed} stdout={result.stdout!r}"
    )
