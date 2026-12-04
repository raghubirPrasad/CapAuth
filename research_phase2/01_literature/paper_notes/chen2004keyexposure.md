> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# chen2004keyexposure: Chameleon Hashing without Key Exposure (ISC 2004)

| Field | Value | Evidence |
|---|---|---|
| Title | Chameleon Hashing Without Key Exposure | Crossref |
| Authors | Xiaofeng Chen, Fangguo Zhang, Kwangjo Kim | Crossref; ePrint 2004/038 page |
| Venue | Information Security (ISC 2004), LNCS, Springer, pp. 87-98, 2004 | Crossref |
| DOI | 10.1007/978-3-540-30144-8_8 | Crossref |
| Preprint | IACR ePrint 2004/038 (received 2004-02-16) | ePrint abstract page |
| File | none; abstract only | this agent |
| Classification | **Contextual**: first key-exposure-free chameleon hash (pairing / gap Diffie-Hellman setting), referred to in AdM's abstract | ePrint 2004/243 abstract page |

## Abstract-level content (paraphrased)
Chameleon hash in a gap Diffie-Hellman group (pairings) that prevents recovery of the recipient's trapdoor after a forgery is exposed; security of the trapdoor rests on CDH; used to build a chameleon signature scheme.

## Follow-up by the same group
Chen, Zhang, Tian, Wei, Kim, "Key-Exposure Free Chameleon Hashing and Signatures Based on Discrete Logarithm Systems", IACR ePrint 2009/035 (received 2009-01-24, last revised 2009-08-13; venue "Unknown" on the ePrint page). The abstract claims the first key-exposure-free DL-based scheme without gap Diffie-Hellman groups. **Open question for the team:** this claim sits uneasily with AdM 2004's DL construction; the likely reason (e.g., a different security model or definition) is UNVERIFIED because neither full text was readable here.

## Relationship to CapAuth
Not used. Pairing-based groups are not in CapAuth's dependency set (SPEC §15). Mention only if the report surveys key-exposure-free chameleon hashes.
