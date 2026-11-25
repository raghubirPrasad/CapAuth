"""Second implementation of SPEC §6, used only to produce the committed vectors.

Imports nothing from capauth, PyNaCl, cryptography or cbor2, so a vector that matches the
package is agreement between two independent implementations. Run: python tests/vectors/make_vectors.py
"""
import hashlib
import hmac
import json
from pathlib import Path

# --- edwards25519, affine, textbook formulas (RFC 8032) ---
P = 2**255 - 19
L = 2**252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, -1, P) % P


def add(a, b):
    (x1, y1), (x2, y2) = a, b
    t = D * x1 * x2 * y1 * y2
    return ((x1 * y2 + x2 * y1) * pow(1 + t, -1, P) % P, (y1 * y2 + x1 * x2) * pow(1 - t, -1, P) % P)


def mul(k, pt):
    out = (0, 1)
    while k:
        if k & 1:
            out = add(out, pt)
        pt, k = add(pt, pt), k >> 1
    return out


def xrecover(y):
    xx = (y * y - 1) * pow(D * y * y + 1, -1, P)
    x = pow(xx, (P + 3) // 8, P)
    if (x * x - xx) % P:
        x = x * pow(2, (P - 1) // 4, P) % P
    return P - x if x & 1 else x


BY = 4 * pow(5, -1, P) % P
B = (xrecover(BY), BY)


def pt_bytes(pt):
    return (pt[1] | (pt[0] & 1) << 255).to_bytes(32, "little")


def ed_sign(seed, msg):
    h = hashlib.sha512(seed).digest()
    a = int.from_bytes(h[:32], "little") & (1 << 254) - 8 | 1 << 254
    pk = pt_bytes(mul(a, B))
    r = int.from_bytes(hashlib.sha512(h[32:] + msg).digest(), "little") % L
    R = pt_bytes(mul(r, B))
    c = int.from_bytes(hashlib.sha512(R + pk + msg).digest(), "little") % L
    return pk, R + ((r + c * a) % L).to_bytes(32, "little")


# --- deterministic CBOR for maps with text keys, arrays, uints, text, bytes, null ---
def head(major, n):
    for size, code in ((0, None), (1, 24), (2, 25), (4, 26), (8, 27)):
        if code is None and n < 24:
            return bytes([major << 5 | n])
        if code and n < 1 << 8 * size:
            return bytes([major << 5 | code]) + n.to_bytes(size, "big")
    raise ValueError(n)


def enc(o):
    if o is None:
        return b"\xf6"
    if isinstance(o, int):
        return head(0, o)
    if isinstance(o, bytes):
        return head(2, len(o)) + o
    if isinstance(o, str):
        return head(3, len(o.encode())) + o.encode()
    if isinstance(o, list):
        return head(4, len(o)) + b"".join(map(enc, o))
    items = sorted((enc(k), enc(v)) for k, v in o.items())
    return head(5, len(items)) + b"".join(k + v for k, v in items)


# --- SPEC §6.1 hash to scalar, §6.4 AdM ---
def raw(x):
    return x if isinstance(x, bytes) else x.to_bytes((x.bit_length() + 7) // 8 or 1, "big")


def H_q(q, tag, *xs):
    h = hashlib.shake_256(tag)
    for x in map(raw, xs):
        h.update(len(x).to_bytes(4, "big") + x)
    return int.from_bytes(h.digest((q.bit_length() + 7) // 8 + 16), "big") % q


class EC:
    alg, q = "ch-ec", L
    pk = staticmethod(lambda x: pt_bytes(mul(x, B)))
    F_of_gk = staticmethod(lambda k: H_q(L, b"capauth/F/v1", pt_bytes(mul(k, B))))
    scalar = staticmethod(lambda n: n.to_bytes(32, "little"))


class DL:
    # RFC 3526 group 14: 2^2048 - 2^1984 - 1 + 2^64 * (floor(2^1918 * pi) + 124476)
    alg = "ch-dl"
    p = None
    q = None
    pk = staticmethod(lambda x: pow(4, x, DL.p).to_bytes(256, "big"))
    F_of_gk = staticmethod(lambda k: pow(4, k, DL.p) % DL.q)
    scalar = staticmethod(lambda n: n.to_bytes(256, "big"))


def pi_floor(bits):
    """floor(2^bits * pi) by Machin's formula with guard bits, so p is derived, not pasted."""
    one = 1 << bits + 64

    def arctan_inv(x):
        total = term = one // x
        n, sign = 3, -1
        while term:
            term //= x * x
            total += sign * (term // n)
            n, sign = n + 2, -sign
        return total

    return 4 * (4 * arctan_inv(5) - arctan_inv(239)) >> 64


DL.p = 2**2048 - 2**1984 - 1 + (pi_floor(1918) + 124476 << 64)
DL.q = (DL.p - 1) // 2


def scalar_from(label, q):
    return H_q(q, b"capauth-test-vector/" + label.encode()) or 1


def open_anchor(G, x, pk, gid, m, k):
    C = H_q(G.q, b"capauth/anchor/v1", gid, pk)
    r = (C + G.F_of_gk(k)) % G.q
    e = H_q(G.q, b"capauth/e/v1", m, r)
    return C, G.scalar(r) + G.scalar((k - e * x) % G.q)


ISSUER_SEED = bytes(range(32))
K_ROOT = bytes(range(32, 64))
ISSUER_PK, _ = ed_sign(ISSUER_SEED, b"")
KID = hashlib.sha256(ISSUER_PK).digest()[:8]
BROKER = "capauth-broker-1"


def grants(alg, pks):
    read = lambda prefix, hi: {"tool": "files", "op": "read", "res": {"prefix": prefix}, "args": {"max_bytes": {"range": [1, hi]}}}
    send = {"tool": "outbox", "op": "send", "res": {"in": ["bob@corp.test"]}, "args": {"subject": {"maxlen": 120}, "body": {"maxlen": 4000}}}
    out = []
    for i, scope in enumerate(([read("/docs/project-a/", 65536), send], [read("/docs/project-a/", 4096), send], [read("/docs/project-a/notes/", 1024)])):
        g = {"v": 1, "gid": bytes([0xA0 + i]) * 16, "sub": "alice", "agt": {"id": f"agent-{i}", "alg": alg, "pk": pks[i]},
             "aud": BROKER, "nbf": 1_700_000_000_000 + i, "exp": 1_700_000_300_000 - i, "scope": scope, "dmax": 2 - i,
             "par": out[-1]["gid"] if out else None, "task": "T07"}
        if not out:
            g["kid"] = KID
        out.append(g)
    return out


def vector(alg):
    v = {"alg": alg, "issuer_seed": ISSUER_SEED, "issuer_pk": ISSUER_PK, "kid": KID, "k_root": K_ROOT}
    G = {"ch-ec": EC, "ch-dl": DL}.get(alg)
    if alg == "ed25519":
        sks = [hashlib.sha256(b"capauth-test-vector/agent" + bytes([i])).digest() for i in range(3)]
        pks = [ed_sign(s, b"")[0] for s in sks]
    elif alg == "macaroon":
        sks, pks = [b""] * 3, [b""] * 3
    else:
        xs = [scalar_from(f"{alg}/x{i}", G.q) for i in range(3)]
        sks, pks = [G.scalar(x) for x in xs], [G.pk(x) for x in xs]
        v["nonces"] = [G.scalar(scalar_from(f"{alg}/k{i}", G.q)) for i in range(3)]
        v["anchors"] = []
    gs = grants(alg, pks)
    v |= {"sks": sks, "pks": pks, "grants": [enc(g) for g in gs]}
    auths = [ed_sign(ISSUER_SEED, b"capauth/root/v1" + enc(gs[0]))[1]]
    if alg == "macaroon":
        tag = hmac.digest(K_ROOT, b"capauth/mac-root/v1" + enc(gs[0]), "sha256")
        v["tags"] = [tag]
        for g in gs[1:]:
            tag = hmac.digest(tag, b"capauth/mac-hop/v1" + enc(g), "sha256")
            v["tags"].append(tag)
        auths = [b"", b"", tag]  # only the leaf tag travels; see docs/DECISIONS.md
    for i in (1, 2):
        if alg == "ed25519":
            auths.append(ed_sign(sks[i - 1], b"capauth/grant/v1" + enc(gs[i]))[1])
        elif G:
            m = hashlib.sha512(b"capauth/grant/v1" + enc(gs[i])).digest()
            C, a = open_anchor(G, xs[i - 1], pks[i - 1], gs[i - 1]["gid"], m, scalar_from(f"{alg}/k{i - 1}", G.q))
            v["anchors"].append(G.scalar(C))
            auths.append(a)
    body = {"v": 1, "rid": b"\x55" * 16, "ts": 1_700_000_100_000, "aud": BROKER,
            "call": {"tool": "files", "op": "read", "res": "/docs/project-a/notes/kickoff.md", "args": {"max_bytes": 1024}},
            "chain": [{"g": g, "auth": a} for g, a in zip(gs, auths)]}
    msg = b"capauth/req/v1" + enc(body)
    if alg == "ed25519":
        pop = ed_sign(sks[2], msg)[1]
    elif G:
        C, pop = open_anchor(G, xs[2], pks[2], gs[2]["gid"], hashlib.sha512(msg).digest(), scalar_from(f"{alg}/k2", G.q))
        v["anchors"].append(G.scalar(C))
    else:
        pop = b""
    return v | {"auths": auths, "req_body": enc(body), "pop": pop, "request": enc(body | {"pop": pop})}


def hexed(o):
    return o.hex() if isinstance(o, bytes) else [hexed(x) for x in o] if isinstance(o, list) else o


if __name__ == "__main__":
    for alg in ("ed25519", "ch-ec", "ch-dl", "macaroon"):
        out = {k: hexed(x) for k, x in vector(alg).items()}
        (Path(__file__).parent / f"{alg}.json").write_text(json.dumps(out, indent=1) + "\n")
