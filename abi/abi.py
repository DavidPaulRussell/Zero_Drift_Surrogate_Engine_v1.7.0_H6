"""B01 ABI (PRP1 80 B, WNT1 96 B, RCP1 96 B), pure-Python Ed25519 (RFC 8032),
and checkpoint hash helpers.

ABI layouts mirror abi/umf_abi.h exactly (packed little-endian).
"""
import hashlib
import struct

PRP1_FMT = "<4sHHHHHHIIBBBB20s32s"
WNT1_FMT = "<4sHHH Q HHHH 32s32s6s".replace(" ", "")
RCP1_FMT = "<4sBBIHH32s32s18s"

PRP1_SIZE = struct.calcsize(PRP1_FMT)
WNT1_SIZE = struct.calcsize(WNT1_FMT)
RCP1_SIZE = struct.calcsize(RCP1_FMT)
assert PRP1_SIZE == 80, PRP1_SIZE
assert WNT1_SIZE == 96, WNT1_SIZE
assert RCP1_SIZE == 96, RCP1_SIZE

QG_BITS = {"QG1": 1, "QG2": 2, "QG3": 4, "QG4": 8}
PROJ_IDS = {"Pi_2b0": 0, "Pi_CF": 1, "Pi_I": 2}


def pack_prp1(*, n_states, n_inputs, n_outputs, epoch_K, tick_limit, code_len,
              stack_max, roles_max, scratch_max, rep_max, program_sha256,
              version=1, flags=0b11):
    return struct.pack(PRP1_FMT, b"PRP1", version, flags, n_states, n_inputs, n_outputs,
                       epoch_K, tick_limit, code_len, stack_max, roles_max, scratch_max,
                       rep_max, b"\x00" * 20, program_sha256)


def unpack_prp1(b):
    f = struct.unpack(PRP1_FMT, b)
    keys = ["magic", "version", "flags", "n_states", "n_inputs", "n_outputs", "epoch_K",
            "tick_limit", "code_len", "stack_max", "roles_max", "scratch_max", "rep_max",
            "reserved", "program_sha256"]
    d = dict(zip(keys, f))
    d["magic"] = d["magic"].decode("ascii")
    return d


def pack_wnt1(*, qg_bits, issued_epoch, n_states, n_inputs, n_outputs, law_sha256,
              witness_sha256, version=1, flags=0):
    return struct.pack(WNT1_FMT, b"WNT1", version, qg_bits, flags, issued_epoch,
                       n_states, n_inputs, n_outputs, 0, law_sha256, witness_sha256,
                       b"\x00" * 6)


def unpack_wnt1(b):
    f = struct.unpack(WNT1_FMT, b)
    keys = ["magic", "version", "qg_bits", "flags", "issued_epoch", "n_states", "n_inputs",
            "n_outputs", "reserved0", "law_sha256", "witness_sha256", "reserved1"]
    d = dict(zip(keys, f))
    d["magic"] = d["magic"].decode("ascii")
    return d


def pack_rcp1(*, projection, epoch, epoch_K, state_dim, state_sha256, chain_sha256, sig_tag, version=1):
    if projection not in PROJ_IDS:
        raise ValueError("unknown projection")
    if len(sig_tag) != 18:
        raise ValueError("sig_tag must be 18 bytes")
    return struct.pack(RCP1_FMT, b"RCP1", version, PROJ_IDS[projection], epoch, epoch_K,
                       state_dim, state_sha256, chain_sha256, sig_tag)


def unpack_rcp1(b):
    f = struct.unpack(RCP1_FMT, b)
    keys = ["magic", "version", "projection_id", "epoch", "epoch_K", "state_dim",
            "state_sha256", "chain_sha256", "sig_tag"]
    d = dict(zip(keys, f))
    d["magic"] = d["magic"].decode("ascii")
    d["projection"] = [k for k, v in PROJ_IDS.items() if v == d["projection_id"]][0]
    return d


CHECKPOINT_DOMAIN = b"Mathematical-Fabric/checkpoint-rp/v1\n"


def checkpoint_digest(state_bytes, prev_chain=b"\x00" * 32, epoch=0):
    return hashlib.sha256(CHECKPOINT_DOMAIN + struct.pack("<Q", epoch) + state_bytes + prev_chain).digest()


# ----------------------------------------------------------------- Ed25519 (RFC 8032)
_Q = 2 ** 255 - 19
_L = 2 ** 252 + 27742317777372353535851937790883648493


def _inv(x):
    return pow(x, _Q - 2, _Q)


_D = (-121665 * _inv(121666)) % _Q
_I = pow(2, (_Q - 1) // 4, _Q)


def _xrecover(y):
    xx = (y * y - 1) * _inv(_D * y * y + 1) % _Q
    x = pow(xx, (_Q + 3) // 8, _Q)
    if (x * x - xx) % _Q != 0:
        x = (x * _I) % _Q
    if x % 2 != 0:
        x = _Q - x
    return x


_BY = 4 * _inv(5) % _Q
_BX = _xrecover(_BY)
_B = (_BX, _BY)


def _edwards(P, Q):
    x1, y1 = P
    x2, y2 = Q
    t = _D * x1 * x2 * y1 * y2 % _Q
    x3 = (x1 * y2 + x2 * y1) * _inv(1 + t) % _Q
    y3 = (y1 * y2 + x1 * x2) * _inv(1 - t) % _Q
    return (x3, y3)


def _scalarmult(P, e):
    if e == 0:
        return (0, 1)
    R = _scalarmult(P, e // 2)
    R = _edwards(R, R)
    if e & 1:
        R = _edwards(R, P)
    return R


def _encodepoint(P):
    x, y = P
    b = bytearray(y.to_bytes(32, "little"))
    if x & 1:
        b[31] |= 0x80
    return bytes(b)


def _decodepoint(s):
    if len(s) != 32:
        raise ValueError("bad point length")
    y = int.from_bytes(s, "little") & ((1 << 255) - 1)
    if y >= _Q:
        raise ValueError("bad point")
    x = _xrecover(y)
    if (x & 1) != (s[31] >> 7):
        x = _Q - x
    P = (x, y)
    if (-x * x + y * y - 1 - _D * x * x * y * y) % _Q != 0:
        raise ValueError("point not on curve")
    return P


def _clamp(h):
    a = bytearray(h[:32])
    a[0] &= 248
    a[31] &= 127
    a[31] |= 64
    return int.from_bytes(a, "little")


def ed25519_public_key(seed):
    h = hashlib.sha512(seed).digest()
    return _encodepoint(_scalarmult(_B, _clamp(h)))


def ed25519_sign(seed, msg):
    h = hashlib.sha512(seed).digest()
    a = _clamp(h)
    prefix = h[32:]
    r = int.from_bytes(hashlib.sha512(prefix + msg).digest(), "little") % _L
    R = _scalarmult(_B, r)
    A = _scalarmult(_B, a)
    k = int.from_bytes(hashlib.sha512(_encodepoint(R) + _encodepoint(A) + msg).digest(), "little") % _L
    S = (r + k * a) % _L
    return _encodepoint(R) + S.to_bytes(32, "little")


def ed25519_verify(public_key, msg, sig):
    try:
        if len(sig) != 64 or len(public_key) != 32:
            return False
        A = _decodepoint(public_key)
        R = _decodepoint(sig[:32])
        S = int.from_bytes(sig[32:], "little")
        if S >= _L:
            return False
        k = int.from_bytes(hashlib.sha512(sig[:32] + public_key + msg).digest(), "little") % _L
        return _scalarmult(_B, S) == _edwards(R, _scalarmult(A, k))
    except Exception:
        return False


def selftest_rfc8032():
    """RFC 8032 section 7.1 TEST 1 (empty message)."""
    seed = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
    pub_exp = "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
    sig_exp = ("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
               "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
    pub = ed25519_public_key(seed)
    sig = ed25519_sign(seed, b"")
    ok = pub.hex() == pub_exp and sig.hex() == sig_exp and ed25519_verify(pub, b"", sig)
    ok = ok and not ed25519_verify(pub, b"x", sig)
    return {"ok": bool(ok), "pub": pub.hex(), "sig": sig.hex()}
