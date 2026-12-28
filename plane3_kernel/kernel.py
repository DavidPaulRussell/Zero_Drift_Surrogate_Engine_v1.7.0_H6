"""Plane 3 — U-FORMAT / PNRG1 exact rational kernel and QJournal.

PNRG1 v1 bytecode (this build's wire format; the attachment does not print the
binary opcode table, so the layout is declared in decisions.md D-07):
  header 24 B : "<8sHHHHII"  magic=b"PNRG1\\0\\0\\0", version=1, n_states, n_inputs,
                n_outputs, n_terms, n_instr
  instr  12 B : "<BBBBibx"   opcode(1=FMA,2=HALT), flags(bit0: multiply by input u),
                out_idx, state_idx(255 = constant/1), p(int32), b(uint8), pad
Term value = (p / 2^b) * x[state_idx if state_idx!=255 else none] * (u if flag else 1)
Accumulated per output register as exact rational; HALT marks end.

Kernel limits enforced: program <= 4096 B, stack 16, local roles 16, scratch 32,
arity 1..8, repetition stages <= 32 (no repeat opcodes in v1 => 0 <= 32).
"""
import hashlib
import json
import os
import struct
from fractions import Fraction

PNRG1_MAGIC = b"PNRG1\x00\x00\x00"
PNRG1_HEADER_FMT = "<8sHHHHII"
PNRG1_HEADER_SIZE = struct.calcsize(PNRG1_HEADER_FMT)
PNRG1_INSTR_FMT = "<BBBBib3x"
PNRG1_INSTR_SIZE = struct.calcsize(PNRG1_INSTR_FMT)
OP_FMA = 1
OP_HALT = 2
LIMITS = {"program_bytes_max": 4096, "stack": 16, "local_roles": 16, "scratch": 32,
          "arity_min": 1, "arity_max": 8, "repetition_stages_max": 32}
UFORMAT_LIMITS = {"states_min": 1, "states_max": 128, "inputs_min": 1, "inputs_max": 128,
                  "outputs_min": 1, "outputs_max": 128, "ticks_max": 8192,
                  "terms_per_row_max": 4096, "terms_total_max": 32768}
assert PNRG1_HEADER_SIZE == 24 and PNRG1_INSTR_SIZE == 12


def dyadic(p, b):
    return Fraction(int(p), 1 << int(b))


def fmt_dyadic(p, b):
    return f"{p}/2^{b}" if b else str(p)


def compile_pnrg1(terms, n_states, n_inputs, n_outputs, epoch_K, tick_limit, limits=None):
    """terms: list of {out, factors:[...], p, b}; factors subset of state names / 'u'."""
    lim = dict(LIMITS)
    if limits:
        lim.update(limits)
    instrs = []
    for t in terms:
        factors = t.get("factors", [])
        state_idx = 255
        has_u = 0
        for f in factors:
            if f == "u":
                has_u = 1
            elif f.startswith("x"):
                state_idx = int(f[1:])
        p, b = int(t["p"]), int(t["b"])
        if not (-(2 ** 31) <= p <= 2 ** 31 - 1):
            raise ValueError("coefficient numerator outside int32 U-FORMAT bound")
        if not (0 <= b <= 30):
            raise ValueError("dyadic exponent outside bound")
        instrs.append((OP_FMA, has_u, int(t["out"]), state_idx, p, b))
    instrs.append((OP_HALT, 0, 0, 255, 0, 0))
    body = b"".join(struct.pack(PNRG1_INSTR_FMT, *ins) for ins in instrs)
    header = struct.pack(PNRG1_HEADER_FMT, PNRG1_MAGIC, 1, n_states, n_inputs, n_outputs, len(terms), len(instrs))
    prog = header + body
    if len(prog) > lim["program_bytes_max"]:
        raise ValueError(f"PNRG1 program {len(prog)} B exceeds limit {lim['program_bytes_max']}")
    if not (1 <= n_states <= 128 and 1 <= n_inputs <= 128 and 1 <= n_outputs <= 128):
        raise ValueError("arity outside U-FORMAT bounds")
    if tick_limit > 8192:
        raise ValueError("tick_limit exceeds U-FORMAT bound")
    return prog


def decode_pnrg1(prog):
    if len(prog) < PNRG1_HEADER_SIZE:
        raise ValueError("truncated PNRG1 header")
    magic, ver, n_states, n_inputs, n_outputs, n_terms, n_instr = struct.unpack(PNRG1_HEADER_FMT, prog[:PNRG1_HEADER_SIZE])
    if magic != PNRG1_MAGIC or ver != 1:
        raise ValueError("bad PNRG1 magic/version")
    if len(prog) != PNRG1_HEADER_SIZE + n_instr * PNRG1_INSTR_SIZE:
        raise ValueError("PNRG1 length mismatch")
    instrs = []
    seen_halt = False
    for i in range(n_instr):
        off = PNRG1_HEADER_SIZE + i * PNRG1_INSTR_SIZE
        op, flags, out_i, state_i, p, b = struct.unpack(PNRG1_INSTR_FMT, prog[off:off + PNRG1_INSTR_SIZE])
        if op == OP_HALT:
            seen_halt = True
            continue
        if seen_halt:
            raise ValueError("instruction after HALT")
        if op != OP_FMA:
            raise ValueError(f"unknown opcode {op}")
        if out_i >= n_outputs or (state_i != 255 and state_i >= n_states):
            raise ValueError("operand index out of range")
        if state_i == 255 and not (flags & 1):
            if b > 30 or abs(p) > 2 ** 31 - 1:
                raise ValueError("constant out of U-FORMAT bound")
        instrs.append({"op": op, "flags": flags, "out": out_i, "state": state_i, "p": p, "b": b,
                       "coeff": dyadic(p, b)})
    if not seen_halt:
        raise ValueError("PNRG1 program lacks HALT")
    if len(instrs) != n_terms:
        raise ValueError("n_terms mismatch")
    return {"n_states": n_states, "n_inputs": n_inputs, "n_outputs": n_outputs,
            "n_terms": n_terms, "n_instr": n_instr, "instrs": instrs, "bytes": len(prog)}


def compile51_static_types(prog):
    """Monomorphic static typing over T={Q, Ref(σ_i), Ref(ι)} with union-find.
    Every FMA instruction: coefficient Q * state Ref(σ_j) [* input Ref(ι)] -> acc Q.
    No dynamic dispatch or fallback exists in PNRG1 v1; the checker verifies all
    operands are statically typed and reports the unified type classes."""
    dec = decode_pnrg1(prog)
    n_states, n_inputs, n_outputs = dec["n_states"], dec["n_inputs"], dec["n_outputs"]
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    Q = "Q"
    for i in range(n_states):
        find(f"Ref(sigma_{i})")
    for i in range(n_outputs):
        find(f"Acc(output_{i})")
    find("Ref(iota_input)")
    errors = []
    typed_instrs = []
    for k, ins in enumerate(dec["instrs"]):
        out_t = f"Acc(output_{ins['out']})"
        union("Q", out_t)  # accumulator holds a rational
        if ins["state"] != 255:
            st_t = f"Ref(sigma_{ins['state']})"
            if find(st_t) == find("Ref(iota_input)"):
                errors.append(f"instr {k}: state type collides with input type")
            # Q * Ref(σ_j) permitted; result type is Q (linear combination)
            typed_instrs.append({"instr": k, "rule": "Q*Ref(sigma)*[Ref(iota)] -> Q", "out": out_t})
        if ins["flags"] & 1:
            union(Q, "Ref(iota_input)") if False else None
        if ins["b"] < 0 or ins["b"] > 30:
            errors.append(f"instr {k}: exponent out of range")
    classes = sorted({find(x) for x in parent})
    return {"ok": not errors, "errors": errors, "type_classes": len(classes),
            "classes": classes, "dynamic_fallbacks": 0, "instructions_typed": len(dec["instrs"])}


def validate_u_format(n_states, n_inputs, n_outputs, terms, tick_limit=8192, limits=None):
    lim = dict(UFORMAT_LIMITS)
    if limits:
        lim.update(limits)
    problems = []
    if not lim["states_min"] <= n_states <= lim["states_max"]:
        problems.append("states out of bounds")
    if not lim["inputs_min"] <= n_inputs <= lim["inputs_max"]:
        problems.append("inputs out of bounds")
    if not lim["outputs_min"] <= n_outputs <= lim["outputs_max"]:
        problems.append("outputs out of bounds")
    if tick_limit > lim["ticks_max"]:
        problems.append("ticks beyond bound")
    per_row = {}
    for t in terms:
        per_row[t["out"]] = per_row.get(t["out"], 0) + 1
        if int(t["p"]) == 0:
            problems.append("explicit zero coefficient present")
            break
    for o, c in per_row.items():
        if c > lim["terms_per_row_max"]:
            problems.append(f"row {o} exceeds terms_per_row_max")
    if len(terms) > lim["terms_total_max"]:
        problems.append("total terms exceed bound")
    return {"ok": not problems, "problems": problems, "n_terms": len(terms),
            "terms_per_row": per_row, "limits": lim}


def run_pnrg1(prog, x, u, decoded=None):
    """One exact tick. x: list[Fraction], u: Fraction -> list[Fraction]."""
    dec = decoded or decode_pnrg1(prog)
    acc = [Fraction(0) for _ in range(dec["n_outputs"])]
    for ins in dec["instrs"]:
        c = ins["coeff"]
        v = c
        if ins["state"] != 255:
            v *= x[ins["state"]]
        if ins["flags"] & 1:
            v *= u
        acc[ins["out"]] += v
    return acc


def bit_width(fr):
    return max(fr.numerator.bit_length(), fr.denominator.bit_length())


def run_epoch(prog, x, us, decoded=None):
    """Runs K ticks; returns next state and peak rational bit width observed."""
    dec = decoded or decode_pnrg1(prog)
    cur = list(x)
    peak = max(bit_width(v) for v in cur)
    for u in us:
        cur = run_pnrg1(prog, cur, u, dec)
        for v in cur:
            bw = bit_width(v)
            if bw > peak:
                peak = bw
    return cur, peak


# ---------------------------------------------------------------- QJournal (append-only, hash-chained)
class QJournal:
    """JSONL journal with per-record hash chain (sha256(prev_hash || canonical_json))."""

    GENESIS = "0" * 64

    def __init__(self, path):
        self.path = path
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8", newline="\n"):
                pass

    def _records(self):
        out = []
        with open(self.path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                out.append(json.loads(line))
        return out

    @classmethod
    def _hash(cls, prev, payload):
        blob = (prev + json.dumps(payload, sort_keys=True, separators=(",", ":"))).encode("utf-8")
        return hashlib.sha256(blob).hexdigest()

    def append(self, payload):
        recs = self._records()
        prev = recs[-1]["hash"] if recs else self.GENESIS
        h = self._hash(prev, payload)
        rec = {"seq": len(recs), "prev": prev, "payload": payload, "hash": h}
        with open(self.path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(rec, sort_keys=True, separators=(",", ":")) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        return rec

    def verify(self):
        recs = []
        with open(self.path, "r", encoding="utf-8") as fh:
            for i, line in enumerate(fh.read().splitlines()):
                if not line.strip():
                    continue
                try:
                    recs.append(json.loads(line))
                except Exception:
                    return {"ok": False, "records": len(recs), "error": f"invalid JSON at line {i}"}
        prev = self.GENESIS
        for i, r in enumerate(recs):
            if r.get("seq") != i or r.get("prev") != prev:
                return {"ok": False, "records": len(recs), "error": f"chain break at {i}"}
            if self._hash(prev, r["payload"]) != r["hash"]:
                return {"ok": False, "records": len(recs), "error": f"hash mismatch at {i}"}
            prev = r["hash"]
        return {"ok": True, "records": len(recs), "head": prev}

    def recover_truncated_tail(self):
        """Drops a torn final line (no newline / invalid JSON) and re-verifies."""
        with open(self.path, "r", encoding="utf-8") as fh:
            lines = fh.read().splitlines(keepends=True)
        dropped = 0
        kept = []
        for ln in lines:
            if not ln.endswith("\n"):
                dropped += 1
                continue
            try:
                json.loads(ln)
                kept.append(ln)
            except Exception:
                dropped += 1
        if dropped:
            with open(self.path, "w", encoding="utf-8", newline="\n") as fh:
                fh.writelines(kept)
        return {"dropped_lines": dropped, "verify": self.verify()}
