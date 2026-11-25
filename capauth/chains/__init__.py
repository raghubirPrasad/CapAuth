"""One ChainMode interface: keygen, valid_pk, mint_root, mint_hop, verify_root, verify_hops, pop, verify_pop."""
from ..chameleon import dl, ec
from .chameleon import ChameleonMode
from .ed25519 import Ed25519Mode
from .macaroon import MacaroonMode

MODES = {m.alg: m for m in (Ed25519Mode(), ChameleonMode("ch-ec", ec), ChameleonMode("ch-dl", dl), MacaroonMode())}
